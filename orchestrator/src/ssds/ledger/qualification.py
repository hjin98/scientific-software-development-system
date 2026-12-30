"""Currentness qualification, witnesses and the non-admission bound (catalogue §23.3-§23.6).

A head is current-qualified only when a witness quorum holds its exact identity
and it extends every checkpoint and the high-water mark the evaluator observes.
Derivation never consults witnesses; Admission, the Interface and the
Dispatcher consult this module before presenting anything as current.
"""

from __future__ import annotations

import contextlib
import errno
import fcntl
import hashlib
import json
import os
import secrets
import stat
import subprocess
import time
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from ssds.core.api.v1 import canonical_json

from .incidents import (INCIDENT_NAMESPACE, INCIDENT_UNCERTAIN, IncidentVerdict, closing_record, incident_body,
                        incident_entry, incident_message, incident_record, incident_signature, incident_verdict,
                        is_file_digest)
from .read import (HARDENED, WITNESS_HISTORY_BOUND, WITNESS_TIMEOUT, Chain, ChainRejected, LedgerEntry, WitnessDeadline, WitnessGitUnavailable,
                   WitnessMetadata, WitnessUnreachable, _WITNESS_REF, _Objects, entry_digest, git_environment, is_digest,
                   is_unit, ledger_head, witness_cause, witness_git, witness_git_error, witness_preflight, witness_ref,
                   witness_tip)
from .schema import ABANDONED, WITNESS_SET, nested_violations
from .signatures import CHECKPOINT_DOMAIN, entry_message, verify_host

DEPLOYMENT_CLASSES = {"LOCAL_TRUST": (1, 1, 1, 0), "TEAM": (3, 2, 2, 0), "HARDENED": (4, 3, 3, 1)}
STATES = ("QUALIFIED", "FORK", "ROLLBACK", "BEHIND", "UNQUALIFIED", "RETIRED", "INTEGRITY_HALT")


def quorum_sound(n: int, q_a: int, r: int, f: int) -> bool:
    """``q_a + r > N + f``: any admission and read quorum share more than ``f`` witnesses."""

    return 0 < q_a <= n and 0 < r <= n and 0 <= f and q_a + r > n + f


@dataclass(frozen=True)
class WitnessSpec:
    id: str
    kind: str  # FILE (local trust only) | GIT | LOG
    location: str


@dataclass(frozen=True)
class WitnessModel:
    deployment_class: str
    n: int
    q_a: int
    r: int
    f: int
    witnesses: tuple[WitnessSpec, ...]

    def _set(self) -> tuple[Any, ...]:  # by ``repr``: a member of another's bytes may be no text, and still compares
        return (self.deployment_class, self.n, self.q_a, self.r, self.f, *sorted(map(repr, self.witnesses)))

    def __eq__(self, other: object) -> bool:
        """Whether it is the same set: its quorums and its members, in whatever order a record names them (HR19)."""

        return self._set() == other._set() if isinstance(other, WitnessModel) else NotImplemented

    def __hash__(self) -> int:
        return hash(self._set())

    @classmethod
    def from_json(cls, raw: Mapping[str, Any]) -> WitnessModel:
        if not WITNESS_SET(raw):
            raise ValueError("a witness set is its class, its quorums and its witnesses: numbers and text")
        return cls(raw["class"], raw["N"], raw["q_a"], raw["r"], raw["f"],
                   tuple(WitnessSpec(w["id"], w["kind"], w["location"]) for w in raw["witnesses"]))

    def to_json(self) -> dict[str, Any]:
        return {"class": self.deployment_class, "N": self.n, "q_a": self.q_a, "r": self.r, "f": self.f,
                "witnesses": [{"id": w.id, "kind": w.kind, "location": w.location} for w in self.witnesses]}

    def validate(self) -> None:
        if self.deployment_class not in DEPLOYMENT_CLASSES:
            raise ValueError(f"unknown deployment class {self.deployment_class}")
        if (self.n, self.q_a, self.r, self.f) != DEPLOYMENT_CLASSES[self.deployment_class]:
            raise ValueError(f"{self.deployment_class} is {DEPLOYMENT_CLASSES[self.deployment_class]}")
        if not quorum_sound(self.n, self.q_a, self.r, self.f):
            raise ValueError("q_a + r > N + f does not hold")
        if len(self.witnesses) != self.n or len({w.id for w in self.witnesses}) != self.n:
            raise ValueError("the witness set has N distinct witnesses")
        for witness in self.witnesses:
            if witness.kind == "FILE" and self.deployment_class != "LOCAL_TRUST":
                raise ValueError("a file witness serves local trust only")
            if witness.kind not in ("FILE", "GIT", "LOG"):
                raise ValueError(f"unknown witness kind {witness.kind}")


def checkpoint_body(ledger_id: str, position: int, entry_digest: str, entry_commit: str, host_key_id: str) -> dict[str, Any]:
    return {"ledger_id": ledger_id, "position": position, "entry_digest": entry_digest,
            "entry_commit": entry_commit, "host_key_id": host_key_id}


def checkpoint_message(body: Mapping[str, Any]) -> bytes:
    return CHECKPOINT_DOMAIN + canonical_json(dict(body))


# -- recovery records and their notices (catalogue §23.3, A23, A24; Phase H HR17) ----------------------------------

#: The entries that choose what the ledger goes on from: nothing follows one that is unfinished (§23.8).
RECOVERY_RECORDS = frozenset({"WITNESS_SET_REDESIGNATION", "LEDGER_LOSS", "FORK_RESOLUTION"})
#: The object in which a record names every set that must hold it, where its own chain does not give them (HR24).
SCOPE_FORMAT = "ssds.recovery-scope/1"
#: One that lists entries that cannot be read as well, and what the human who signs the record states of them (HR29).
SCOPE_FORMAT_UNREADABLE = "ssds.recovery-scope/2"
UNREADABLE = ("I state that no copy of the ledger continues after the entries listed as unreadable, except the entries this "
              "record abandons and the chain it goes on from.")


def is_recovery(entry: LedgerEntry) -> bool:
    kind = (entry.lifecycle or {}).get("kind")
    return isinstance(kind, str) and kind in RECOVERY_RECORDS


def scope_refs(record: Mapping[str, Any]) -> list[str | None]:
    """The digests of the scopes ``record`` references: every reference of a loss or a resolution is one, and so is each
    after a redesignation's first, which is its report (HR17, HR24). A record has at most one."""

    refs = record.get("refs")
    if not isinstance(refs, list):
        return []
    return [ref["digest"] if isinstance(ref, Mapping) and isinstance(ref.get("digest"), str) else None
            for ref in (refs[1:] if record["kind"] == "WITNESS_SET_REDESIGNATION" else refs)]


@dataclass(frozen=True)
class Scope:
    """A record's scope: the sets that must hold it, in the order they are written, those a human states lost, and those
    the changes it lists name; and the entries, by place and digest, that name something which cannot be read."""

    stages: tuple[WitnessModel, ...]
    lost: tuple[WitnessModel, ...]
    changes: tuple[WitnessModel, ...]
    unreadable: tuple[tuple[int, str], ...] = ()

    @classmethod
    def decode(cls, data: bytes) -> Scope | None:
        try:
            raw = json.loads(data)
            listed = raw["format"] == SCOPE_FORMAT_UNREADABLE
            if set(raw) != {"format", "stages", "lost", "changes", "statement", *(["unreadable"] if listed else [])} \
                    or raw["format"] not in (SCOPE_FORMAT, SCOPE_FORMAT_UNREADABLE):
                return None
            unreadable = tuple((e["position"], e["digest"]) for e in raw["unreadable"]) if listed else ()
            if listed and not (unreadable and all(type(p) is int and is_digest(d) for p, d in unreadable) and (
                    raw["statement"].endswith(" " + UNREADABLE) if raw["lost"] else raw["statement"] == UNREADABLE)):
                return None
            found = cls(*(tuple(map(WitnessModel.from_json, sets)) for sets in (
                raw["stages"], raw["lost"], [change["witnesses"] for change in raw["changes"]])), unreadable)
            for model in found.sets:
                model.validate()
            return found if found.stages else None
        except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
            return None

    @property
    def sets(self) -> tuple[WitnessModel, ...]:
        return self.stages + self.lost + self.changes


@dataclass(frozen=True)
class Notice:
    """What a witness keeps beside the checkpoint of a change of witness set, and of a recovery record that sets its own
    chain does not put in force must hold: the ledger entry itself, and its scope (§23.3). It says where else the ledger
    may go on."""

    entry_json: bytes
    signature: bytes
    scope: bytes | None = None

    @classmethod
    def of(cls, entry: LedgerEntry) -> Notice:
        return cls(entry.entry_json, entry.signature,
                   next((entry.objects[d] for d in scope_refs(entry.lifecycle) if d in entry.objects), None))

    def encode(self) -> bytes:
        return canonical_json({"entry": self.entry_json.decode("utf-8"), "signature": self.signature.hex(),
                               **({} if self.scope is None else {"scope": self.scope.decode("utf-8")})})

    @classmethod
    def decode(cls, data: bytes) -> Notice | None:
        try:
            raw = json.loads(data)
            if not {"entry", "signature"} <= set(raw) <= {"entry", "signature", "scope"}:
                return None
            return cls(raw["entry"].encode("utf-8"), bytes.fromhex(raw["signature"]),
                       raw["scope"].encode("utf-8") if "scope" in raw else None)
        except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
            return None

    def record(self, checkpoint: Checkpoint, host_keys: Mapping[str, str]) -> dict[str, Any] | None:
        """The recovery record this notice carries, where it counts as ``checkpoint``'s: the entry that checkpoint names,
        signed by a genesis Admission key, with the scope its record references and no other. None for anything else,
        which is no notice."""

        try:
            if entry_digest(self.entry_json, self.signature) != checkpoint.entry_digest:
                return None
            entry = json.loads(self.entry_json)
            key, record = host_keys.get(entry["host_key_id"]), entry["lifecycle"]
            if key is None or (entry["ledger_id"], entry["position"]) != (checkpoint.ledger_id, checkpoint.position) \
                    or record["kind"] not in RECOVERY_RECORDS:
                return None
            if scope_refs(record) != ([] if self.scope is None else ["sha256:" + hashlib.sha256(self.scope).hexdigest()]):
                return None
            if record["kind"] == "FORK_RESOLUTION" and self.scope is None or nested_violations(record):
                return None
            return record if verify_host(key, entry_message(self.entry_json), self.signature) else None
        except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
            return None


def named_set(record: Mapping[str, Any]) -> WitnessModel | None:
    """The set a redesignation or a loss names, or None where it does not parse. A resolution names none."""

    if record["kind"] == "FORK_RESOLUTION":
        return None
    try:
        fields = record["fields"]
        return WitnessModel.from_json(fields["witnesses"] if record["kind"] == "WITNESS_SET_REDESIGNATION"
                                      else fields["controls"]["witnesses"])
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


@dataclass(frozen=True)
class Checkpoint:
    ledger_id: str
    position: int
    entry_digest: str
    entry_commit: str
    host_key_id: str
    signature: str  # hex
    #: what the witness keeps beside it (Phase H HR17): no part of its bytes, its signature or its equality
    notice: Notice | None = field(default=None, compare=False, repr=False)

    @classmethod
    def from_json(cls, raw: Mapping[str, Any]) -> Checkpoint:
        return cls(raw["ledger_id"], raw["position"], raw["entry_digest"], raw["entry_commit"], raw["host_key_id"],
                   raw["signature"])

    def body(self) -> dict[str, Any]:
        return checkpoint_body(self.ledger_id, self.position, self.entry_digest, self.entry_commit, self.host_key_id)

    def to_json(self) -> dict[str, Any]:
        return {**self.body(), "signature": self.signature}

    def signable(self) -> bool:
        """Whether its fields have a checkpoint's types. One without them was never signed, and could not be checked."""

        with contextlib.suppress(TypeError, ValueError):
            bytes.fromhex(self.signature)
            return type(self.position) is int and 0 <= self.position < 2**53 and all(
                isinstance(v, str) and v.isascii() for v in (self.ledger_id, self.entry_digest, self.entry_commit,
                                                             self.host_key_id))
        return False

    def authentic(self, host_keys: Mapping[str, str]) -> bool:
        key = host_keys.get(self.host_key_id)
        return key is not None and verify_host(key, checkpoint_message(self.body()), bytes.fromhex(self.signature))

    def noted(self, host_keys: Mapping[str, str]) -> bool:
        """Whether its notice came with it, and counts."""

        return self.notice is not None and self.notice.record(self, host_keys) is not None

    @property
    def name(self) -> str:
        """The name it is kept under; its notice has the same one with the suffix ``.notice``."""

        return f"{self.position:012d}-{self.entry_digest.removeprefix('sha256:')}.json"


#: The most bytes read of a file that a witness keeps (Manual §25.4; Phase H H7R3): a checkpoint or a statement is a few
#: hundred, and a notice holds a ledger entry and its scope.
WITNESS_FILE_BOUND, NOTICE_BOUND = 1 << 20, 16 << 20


#: The levels of a request and of an object's text; of any JSON text that may carry one, since a wrapper adds levels;
#: and that text's bytes, six times a request's 8 MiB, since JSON may write one byte as six (Phase H H7R5).
MAX_DEPTH, JSON_DEPTH, JSON_BYTES = 64, 128, 48 << 20


def too_deep(value: Any, limit: int = MAX_DEPTH) -> bool:
    """Nesting deeper than the bound, measured without recursion, so no input can exhaust the stack."""

    stack = [(value, 1)]
    while stack:
        item, depth = stack.pop()
        if isinstance(item, (Mapping, list, tuple)):
            if depth > limit:
                return True
            children = item.values() if isinstance(item, Mapping) else item
            stack.extend((child, depth + 1) for child in children)
    return False


def decode_json(data: bytes) -> Any:
    """The value of JSON text from outside; ``ValueError`` for text that is none, or that is nested deeper than
    ``JSON_DEPTH`` (Phase H H7R5). Its caller bounds the text's size before reading it."""

    try:
        value = json.loads(data)
        if not too_deep(value, JSON_DEPTH):
            return value
    except RecursionError:
        pass
    raise ValueError(f"JSON nested deeper than {JSON_DEPTH} levels")


def read_whole(path: Path, bound: int) -> bytes:
    """The bytes of the regular file ``path``, at most ``bound`` of them; ``OSError`` for anything else (Phase H H7R3).
    It is opened once, through no link, and never waited for, as a pipe would be."""

    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as why:
        if why.errno != errno.ELOOP:
            raise
        raise OSError(why.errno, "a link, which is not followed") from None
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise OSError(errno.EINVAL, "not a regular file")
        data = bytearray()
        while chunk := os.read(descriptor, 1 << 16):
            data += chunk
            if len(data) > bound:
                raise OSError(errno.EFBIG, f"larger than {bound} bytes")
        return bytes(data)
    finally:
        os.close(descriptor)


@dataclass(frozen=True)
class Unjudged:
    """A file that a witness keeps, or may keep, and that cannot be read whole, or its folder, which cannot be listed: what
    it says is not known, and is never taken as nothing (Phase H H7R3)."""

    file: Path
    cause: str

    @classmethod
    def of(cls, file: Path, why: OSError) -> Unjudged:
        return cls(file, why.strerror or str(why))

    def at(self, witness: WitnessSpec) -> str:
        return f"witness {witness.id!r}: {self.file} cannot be read: {self.cause}"


def _decode_checkpoint(data: bytes, notice: bytes | None) -> Checkpoint | None:
    try:
        found = Checkpoint.from_json(json.loads(data))
        if not found.signable():
            return None
    except (KeyError, TypeError, ValueError, RecursionError):
        return None  # read whole, and no checkpoint: it holds nothing
    return replace(found, notice=None if notice is None else Notice.decode(notice))


def _decode_retirement(data: bytes) -> RetirementStatement | None:
    try:
        found = RetirementStatement.from_json(json.loads(data))
        canonical_json(found.body)  # a body with no such form was signed by nobody
        return replace(found, signatures=tuple(s for s in found.signatures if "".join(s).isascii()))
    except (KeyError, TypeError, ValueError, AttributeError, RecursionError):
        return None


class FileWitness:
    """An append-only directory witness on another medium (local trust only, catalogue §23.3)."""

    def __init__(self, root: Path) -> None:
        self.root = root
        #: the files for which the last :meth:`read` gave no report
        self.unread: tuple[Unjudged, ...] = ()

    def directory(self, ledger_id: str) -> Path:
        return self.root / ledger_id

    def _reachable(self) -> bool:
        try:
            return stat.S_ISDIR(os.stat(self.root).st_mode)
        except (OSError, ValueError):
            return False

    def read(self, ledger_id: str) -> list[Checkpoint] | None:
        """Every checkpoint the witness holds for the ledger, each with its notice, or None when it gives no report: it
        is unreachable, or its folder is there and cannot be listed, or a checkpoint or the notice beside it is there and
        cannot be read whole (Phase H H7R3). Such a file or folder may hide a higher checkpoint, so it is not passed
        over; ``unread`` then names each. A notice is written
        first (HR17), so a checkpoint read here was written with the one read after it. A notice without its checkpoint
        is never looked at."""

        self.unread = ()
        folder = self.directory(ledger_id)
        names, why = self.listing(ledger_id)
        if names is None:
            if why is not None and not isinstance(why, (FileNotFoundError, NotADirectoryError)):
                self.unread = (Unjudged.of(folder, why),)
            return None
        listed, out, unread = set(names), [], []
        for name in names:
            if not name.endswith(".json"):
                continue
            data = notice = None
            path, beside = folder / name, (folder / name).with_suffix(".notice")
            try:
                data = read_whole(path, WITNESS_FILE_BOUND)
            except OSError as why:
                unread.append(Unjudged.of(path, why))
            try:
                notice = read_whole(beside, NOTICE_BOUND)
            except OSError as why:
                if not isinstance(why, FileNotFoundError) or beside.name in listed:  # there, or gone since the listing
                    unread.append(Unjudged.of(beside, why))
            if unread:
                continue
            found = _decode_checkpoint(data, notice)
            if found is not None:
                out.append(found)
        self.unread = tuple(unread)
        return None if unread else out

    def names(self, ledger_id: str) -> list[str] | None:
        """The files the witness keeps for the ledger, or None when it does not answer. One whose folder cannot be listed
        does not: that it holds nothing is said only by a listing (Phase H H3R8)."""

        return self.listing(ledger_id)[0]

    def listing(self, ledger_id: str) -> tuple[list[str] | None, OSError | None]:
        """:meth:`names`, and why there are none, from one look."""

        try:
            if not stat.S_ISDIR(os.stat(self.root).st_mode):
                return None, None
            return sorted(os.listdir(self.directory(ledger_id))), None
        except ValueError:  # a location that no path can have
            return None, None
        except OSError as why:
            return None, why

    def stored(self, ledger_id: str, name: str) -> bytes:
        """The exact bytes of a file that the witness keeps for the ledger; ``OSError`` where they cannot be read."""

        return read_whole(self.directory(ledger_id) / name, WITNESS_FILE_BOUND)

    def unmounted(self, ledger_id: str) -> bool:
        """Whether the root is there without the ledger's folder, as an empty mount point is while its medium is away
        (Phase H H3R8). A folder that is there and cannot be looked at is not this."""

        try:
            os.lstat(self.directory(ledger_id))
        except FileNotFoundError:
            return self._reachable()
        except (OSError, ValueError):
            return False
        return False

    def statement(self, ledger_id: str) -> RetirementStatement | Unjudged | None:
        """The retirement statement the witness holds for the ledger, or None: an unreachable witness, no file, or one
        that is not a closed-shape regular file (a bare marker is none). It is :class:`Unjudged` where the folder cannot
        be searched or the file cannot be read whole: one statement retires the ledger, so what may be there is not
        taken as nothing (Phase H H7R3)."""

        path = self.directory(ledger_id) / RETIREMENT_FILE
        try:
            if not stat.S_ISREG(os.lstat(path).st_mode):
                return None
        except (FileNotFoundError, NotADirectoryError, ValueError):  # ValueError: a location that no path can have
            return None
        except OSError as why:
            return Unjudged.of(path, why)
        try:
            data = read_whole(path, WITNESS_FILE_BOUND)
        except OSError as why:
            return Unjudged.of(path, why)
        return _decode_retirement(data)


def witness_file_bound(name: str) -> int | None:
    if name.endswith(".notice"):
        return NOTICE_BOUND
    if name == RETIREMENT_FILE or name.endswith(".json"):
        return WITNESS_FILE_BOUND
    return None


@dataclass(frozen=True)
class _WitnessLook:
    tip: str | None = None
    files: dict[str, bytes] | None = None
    left: int = 0
    checkpoints: tuple[Checkpoint, ...] = ()
    retirement: RetirementStatement | Unjudged | None = None
    issue: Unjudged | None = None
    unavailable: bool = False
    expired: bool = False


class GitWitness:
    """A snapshot per ledger ID of one local bare Git witness (catalogue §23.3)."""

    def __init__(self, root: Path, locks: Sequence[int] = ()) -> None:
        self.root = root
        self.locks = tuple(locks)
        self.unread: tuple[Unjudged, ...] = ()
        self._looks: dict[str, _WitnessLook] = {}

    def _tip(self, ref: str, deadline: float) -> str | None:
        witness_preflight(self.root, deadline, read_whole)
        return witness_tip(self.root, ref, deadline, SETTLE_ATTEMPTS, read_whole)

    def _look(self, ledger_id: str, deadline: float) -> _WitnessLook:
        item = self.root
        judged = False
        retirement = None
        batch = None
        try:
            ref = witness_ref(ledger_id)
            item = self.root / ref
            tip = self._tip(ref, deadline)
            if tip is None:
                return _WitnessLook(files={}, left=WITNESS_HISTORY_BOUND)
            batch = _Objects(self.root, deadline=deadline)
            selected: dict[str, str] = {}
            commit = tip
            visited: set[str] = set()
            while commit is not None:
                if commit in visited:
                    raise ChainRejected(f"{commit}: cyclic witness history")
                visited.add(commit)
                tree, commit = batch.witness_commit(commit)
                selected.update(batch.witness_tree(tree))  # Walking backwards gives the oldest occurrence.
            files = {}
            where = item
            if RETIREMENT_FILE in selected:
                item = self.root / f"{ref}:{RETIREMENT_FILE}"
                raw = batch.read(selected[RETIREMENT_FILE], "blob", bound=WITNESS_FILE_BOUND)[1]
                retirement = _decode_retirement(raw)
                files[RETIREMENT_FILE] = raw
            judged = True
            for name, oid in selected.items():
                if name != RETIREMENT_FILE:
                    item = self.root / f"{ref}:{name}"
                    files[name] = batch.read(oid, "blob", bound=witness_file_bound(name))[1]
            item = where
            batch.close()
            checkpoints = []
            for name in sorted(files):
                if time.monotonic() >= deadline:
                    raise WitnessDeadline()
                if name.endswith(".json"):
                    checkpoint = _decode_checkpoint(files[name], files.get(Path(name).with_suffix(".notice").name))
                    if checkpoint is not None:
                        checkpoints.append(checkpoint)
            return _WitnessLook(tip, files, batch.left, tuple(checkpoints), retirement)
        except WitnessUnreachable:
            return _WitnessLook()
        except (ChainRejected, OSError, ValueError) as why:
            if batch is not None:
                batch.abort()
            if isinstance(why, WitnessMetadata):
                item = why.path
            issue = Unjudged(item, witness_cause(getattr(why, "strerror", None) or str(why)))
            return _WitnessLook(retirement=retirement if judged else issue, issue=issue,
                                unavailable=isinstance(why, WitnessGitUnavailable),
                                expired=isinstance(why, WitnessDeadline))

    def _snapshot(self, ledger_id: str) -> _WitnessLook:
        if ledger_id not in self._looks:
            self._looks[ledger_id] = self._look(ledger_id, time.monotonic() + WITNESS_TIMEOUT)
        look = self._looks[ledger_id]
        self.unread = (look.issue,) if look.issue is not None else ()
        return look

    def read(self, ledger_id: str) -> list[Checkpoint] | None:
        look = self._snapshot(ledger_id)
        return list(look.checkpoints) if look.files is not None else None

    def names(self, ledger_id: str) -> list[str] | None:
        look = self._snapshot(ledger_id)
        return sorted(look.files) if look.files is not None else None

    def statement(self, ledger_id: str) -> RetirementStatement | Unjudged | None:
        return self._snapshot(ledger_id).retirement

    def stored(self, ledger_id: str, name: str) -> bytes:
        """The selected bytes of a file that :meth:`names` lists."""

        return self._snapshot(ledger_id).files[name]

    def shared(self, begun: str | None = None) -> str | None:
        """Why the store, which answered, does not serve witnesses alone, or None (Phase H H3R9): it has a ref elsewhere,
        or Git does not list its refs whole; or it has one of the ledger ``begun``, whatever that holds. It is never
        asked of a set in force."""

        try:
            found = witness_git(self.root, ["for-each-ref", "--format=%(refname)"], time.monotonic() + WITNESS_TIMEOUT,
                                limit=1 << 20)
        except (ChainRejected, OSError) as why:
            return f"cannot list its refs: {witness_cause(str(why))}"
        if found.returncode != 0 or found.stderr:
            return f"cannot list its refs: {witness_git_error(found)}"
        refs = found.stdout.decode("utf-8", "backslashreplace").splitlines()
        if begun is not None and witness_ref(begun) in refs:
            return "already holds something for this ledger"
        other = next((ref for ref in refs if not ref.startswith(_WITNESS_REF)), None)
        return None if other is None else f"has the ref {other}, so it does not serve SSDS alone"


def witness_object(spec: WitnessSpec, locks: Sequence[int] = ()) -> FileWitness | GitWitness | None:
    """What reads and writes ``spec``, for one look: None where this SSDS reaches nothing, which is a ``LOG`` or a location
    that is not absolute. ``locks`` are the descriptors that a process which moves a ref keeps."""

    root = Path(spec.location)
    if not root.is_absolute():
        return None
    return FileWitness(root) if spec.kind == "FILE" else GitWitness(root, locks) if spec.kind == "GIT" else None


#: What each class supposes, in the catalogue's words (§23.3), and why no view says that it is so (Phase H H3R12).
_PREMISES = {
    "LOCAL_TRUST": "the single witness is on another medium under the same user and is not rolled back together with the "
                   "replica",
    "TEAM": "witnesses under three administrative controls",
    "HARDENED": "one witness may be faulty"}
_NOT_SHOWN = ("every witness is a path on this host, so SSDS cannot show another medium, separate administration or "
              "independent faults")


def deployment(model: WitnessModel, home: Path) -> dict[str, Any]:
    """What a view says of a witness set (§23.3; Phase H H3R12). It decides nothing."""

    def within(location: str) -> bool:
        # a set that an entry names, but none could be put there; a link to itself is a RuntimeError before Python 3.13
        with contextlib.suppress(OSError, ValueError, RuntimeError):
            return Path(location).resolve().is_relative_to(home.resolve())
        return False

    logs = [w.id for w in model.witnesses if w.kind == "LOG"]
    inside = [w.id for w in model.witnesses if w.kind == "FILE" and within(w.location)]
    return {"class": model.deployment_class, "N": model.n, "q_a": model.q_a, "r": model.r, "f": model.f,
            "premise": _PREMISES.get(model.deployment_class), "established": False,
            "reason": (f"this SSDS cannot reach the LOG witnesses {logs}" if logs else _NOT_SHOWN)
            + "".join(f"; the witness {w!r} lies in the SSDS home" for w in inside)}


# -- retirement statements (catalogue §23.3-§23.4, §24.2; Phase F step 7a, reading F45) ----------------------------
#
# A ledger is retired by a human-gated LINEAGE_RETIREMENT lifecycle entry; Admission then publishes a retirement
# statement to the witnesses, signed by its host key like a checkpoint, naming that entry as the ledger's last, whose
# approval the chain carries. A participant reads RETIRED when any witness of the lineage holds one that verifies
# (SD-373, SD-375; Phase H HR9). A publication is complete when q_a witnesses of the set in force hold it (HR11).

#: Retirement statements are signed apart from entries and checkpoints.
RETIREMENT_DOMAIN = b"ssds.retirement.v1"
#: The file a witness retains the statement in, beside the ledger's checkpoints.
RETIREMENT_FILE = "RETIREMENT"
_RETIREMENT_BODY = ("ledger_id", "kind", "last_position", "last_entry_digest", "successor_ledger_id",
                    "successor_genesis_digest")


def retirement_message(body: Mapping[str, Any]) -> bytes:
    return RETIREMENT_DOMAIN + canonical_json(dict(body))


@dataclass(frozen=True)
class RetirementStatement:
    """``{ledger_id, kind: RETIREMENT, last_position, last_entry_digest, successor_ledger_id,
    successor_genesis_digest, signatures}`` (§23.3)."""

    body: dict[str, Any]
    signatures: tuple[tuple[str, str], ...]  # (host key id, hex signature)

    @classmethod
    def from_json(cls, raw: Mapping[str, Any]) -> RetirementStatement:
        if set(raw) != {*_RETIREMENT_BODY, "signatures"} or not isinstance(raw["signatures"], list):
            raise ValueError("not a retirement statement")
        signatures = tuple((s["key_id"], s["signature"]) for s in raw["signatures"])
        if not all(isinstance(k, str) and isinstance(v, str) for k, v in signatures):
            raise ValueError("a signature is a key id and a hex string")
        return cls({k: raw[k] for k in _RETIREMENT_BODY}, signatures)

    def to_json(self) -> dict[str, Any]:
        return {**self.body, "signatures": [{"key_id": k, "signature": v} for k, v in self.signatures]}

    def authentic(self, host_keys: Mapping[str, str]) -> bool:
        """Signed by a host key of the trust roots."""

        message = retirement_message(self.body)
        for key_id, signature in self.signatures:
            try:
                if key_id in host_keys and verify_host(host_keys[key_id], message, bytes.fromhex(signature)):
                    return True
            except ValueError:
                continue
        return False


def retirement_verified(statement: RetirementStatement | Unjudged | None, ledger_id: str, host_keys: Mapping[str, str],
                        chain: Chain | None = None) -> bool:
    """Whether ``statement`` names ``ledger_id``, is well formed and is signed under the trust roots ``host_keys``.
    With ``chain``, only the replay of a ``/1`` gate receipt's rule, it must also name the ``LINEAGE_RETIREMENT`` entry
    where that chain holds its last position; no live reader asks that (SD-375; Phase H HR8, HR9)."""

    if not isinstance(statement, RetirementStatement) or statement.body["ledger_id"] != ledger_id \
            or statement.body["kind"] != "RETIREMENT" or not statement.authentic(host_keys):
        return False
    position = statement.body["last_position"]
    if not isinstance(position, int) or isinstance(position, bool) or position < 1:
        return False
    if chain is None or position >= len(chain.entries):
        return True
    last = chain.entries[position]
    lifecycle = last.lifecycle or {}
    return last.digest == statement.body["last_entry_digest"] and lifecycle.get("kind") == "LINEAGE_RETIREMENT"


def retires(statement: RetirementStatement | Unjudged | None, ledger_id: str, host_keys: Mapping[str, str]) -> bool:
    """The statement test every reader and the recovery gate share (SD-373, SD-375; Phase H HR9): one statement that
    names this ledger, is well formed and is signed by a genesis Admission key. It is matched to no chain."""

    try:
        return retirement_verified(statement, ledger_id, host_keys)
    except (TypeError, ValueError, RecursionError):  # a body canonical JSON cannot encode was signed by nobody
        return False


def retirement_held(statements: Iterable[RetirementStatement | None], q_a: int, ledger_id: str,
                    host_keys: Mapping[str, str], chain: Chain | None = None) -> bool:
    """The rule ``/1`` gate receipts were made under, kept for their replay alone (Phase H HR8): ``q_a`` witnesses hold
    one and the same verified statement, one statement per witness; distinct ones never add up (review 749b37d N2)."""

    held: dict[bytes, int] = {}
    for s in statements:
        if retirement_verified(s, ledger_id, host_keys, chain):
            identity = canonical_json(s.to_json())
            held[identity] = held.get(identity, 0) + 1
    return max(held.values(), default=0) >= q_a


@dataclass(frozen=True)
class HighWaterMark:
    position: int
    entry_digest: str


#: How long a process waits for another's lock before it refuses, in seconds, and how often it asks.
LOCK_WAIT = 30.0
_LOCK_POLL = 0.02
#: How many times a head is read again because the ledger or the mark moved meanwhile, before its reader refuses.
SETTLE_ATTEMPTS = 5


@contextlib.contextmanager
def exclusive(path: Path) -> Iterator[int]:
    """Hold the exclusive ``flock`` on the regular file ``path``, created private if absent (Phase H HR6); the value is
    its descriptor. A child process given that descriptor holds the lock too, until it ends.

    The kernel releases it when its holder ends, however it ends. The wait is bounded by ``LOCK_WAIT``, then refuses
    (:class:`StateRefused`). Two openings conflict even in one process, so an operation takes a lock once."""

    try:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    except OSError as exc:
        raise StateRefused(f"the lock {path} cannot be opened: {exc.strerror}") from None
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise StateRefused(f"the lock {path} is not a regular file")
        deadline = time.monotonic() + LOCK_WAIT
        while True:
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise StateRefused(f"another process holds {path}; waited {LOCK_WAIT:g} seconds") from None
                time.sleep(_LOCK_POLL)
            except OSError as exc:
                raise StateRefused(f"the lock {path} cannot be taken: {exc.strerror}") from None
        yield descriptor
    finally:
        os.close(descriptor)


class HighWaterStore:
    """A participant's high-water mark, in its private operator state: a compare-and-set (Phase H HR6; C-H1).

    What a mark means is decided by qualification alone; this store only refuses to replace a mark, or to keep a head
    of a chain, that is no longer the one the qualification read."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = path.with_name("high-water.lock")

    def get(self) -> HighWaterMark | None:
        """The stored mark, or None when none is stored; one that cannot be read refuses and is never "no mark"."""

        try:
            raw = json.loads(self.path.read_bytes())
        except FileNotFoundError:
            return None
        except (OSError, ValueError, RecursionError) as exc:
            raise StateRefused(f"the high-water mark {self.path} cannot be read: {exc}") from None
        if not isinstance(raw, dict) or set(raw) != {"position", "entry_digest"} or type(raw["position"]) is not int \
                or raw["position"] < 0 or not is_digest(raw["entry_digest"]):
            raise StateRefused(f"the high-water mark {self.path} is malformed")
        return HighWaterMark(raw["position"], raw["entry_digest"])

    @contextlib.contextmanager
    def moving(self, writer: int) -> Iterator[tuple[int, int]]:
        """The mark's lock, which every move of the ledger's ref holds: no reader's check and write straddle one. The
        value is both locks, the held ``writer``'s and this one, for the process that moves the ref: it keeps them if
        this one is killed, so nobody else takes them while the ref can still move."""

        with exclusive(self.lock) as mark:
            yield writer, mark

    def advance(self, seen: HighWaterMark | None, head: HighWaterMark, unmoved: Callable[[], bool],
                pin: Callable[[], None] | None = None,
                incidents: Callable[[], None] | None = None) -> bool:
        """Keep ``head``, qualified with the mark ``seen``. Under the mark's lock it is written only when the stored
        mark is still ``seen`` and ``unmoved()`` says the ledger ref is still where the qualified chain was read;
        otherwise nothing is written and the answer is False: read and qualify again. It may lower the mark, where an
        admitted loss abandoned the old one. A mark already at ``head`` is kept without a write. ``pin`` writes the
        genesis of the chain that qualified, where none is pinned yet: under the same lock, before the mark, and also
        where the mark does not move (Phase H HR10). Incident lapses require the exact mark and ref read,
        even where the mark does not move (§24.2)."""

        if pin is None and incidents is None and self.get() == head:
            return True
        with exclusive(self.lock):
            stored = self.get()
            if incidents is not None:
                if stored != seen or not unmoved():
                    return False
                incidents()
            elif (stored != head and stored != seen
                  or (stored != head or pin is not None) and not unmoved()):
                return False
            if pin is not None:
                pin()
            if stored == head:
                return True
            try:
                publish_private(self.path, canonical_json({"position": head.position,
                                                           "entry_digest": head.entry_digest}))
            except OSError as exc:
                raise StateRefused(f"the high-water mark {self.path} cannot be written: {exc.strerror}") from None
            return True


@dataclass(frozen=True)
class PinnedGenesis:
    """The genesis entry this host's operator state pins (Phase H HR10; F45): its digest, and the Admission keys and
    the witness set its content declares. ``missing`` names each of these the stored object does not give; a digest
    that is missing (None) matches no chain."""

    digest: str | None
    keys: Mapping[str, str]
    witnesses: tuple[WitnessSpec, ...]
    missing: tuple[str, ...] = ()

    @staticmethod
    def encode(genesis: LedgerEntry) -> bytes:
        """What is stored: the entry's own bytes and signature, which its digest covers, and that digest."""

        return canonical_json({"entry": genesis.entry_json.decode("utf-8"), "signature": genesis.signature.hex(),
                               "digest": genesis.digest})

    @classmethod
    def decode(cls, data: bytes, ledger_id: str) -> PinnedGenesis:
        try:
            raw = json.loads(data)
            if not isinstance(raw, dict) or set(raw) != {"entry", "signature", "digest"}:
                raise ValueError("not a pinned genesis")
            entry_json = raw["entry"].encode("utf-8")
            if entry_digest(entry_json, bytes.fromhex(raw["signature"])) != raw["digest"]:
                raise ValueError("another digest")
            entry = json.loads(entry_json)
            if entry["ledger_id"] != ledger_id or entry["position"] != 0:
                raise ValueError("another entry")
            fields = entry["lifecycle"]["fields"]
        except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
            return cls(None, {}, (), ("the pinned genesis does not match its own digest or is not this ledger's",))
        missing, keys, witnesses = [], {}, ()
        try:
            keys = {k["id"]: k["public_key"] for k in fields["trust_roots"]["admission_keys"]}
        except (AttributeError, KeyError, TypeError):
            pass
        if not keys:
            missing.append("the pinned genesis declares no Admission key")
        try:
            model = WitnessModel.from_json(fields["witnesses"])
            model.validate()
            witnesses = model.witnesses
        except (AttributeError, KeyError, TypeError, ValueError):
            missing.append("the pinned genesis declares no sound witness set")
        return cls(raw["digest"], keys, witnesses, tuple(missing))


def write_all(descriptor: int, data: bytes) -> None:
    """Write every byte or raise: ``os.write`` may return a short count (Review b341109 A-B13)."""

    view = memoryview(data)
    while view:
        written = os.write(descriptor, view)
        if written <= 0:
            raise OSError("no progress writing operator state")
        view = view[written:]


def publish_private(path: Path, data: bytes) -> None:
    """The one way operator state is written: a fresh file, then an atomic rename over the name.

    The bytes go into a newly created file (``O_CREAT | O_EXCL | O_NOFOLLOW``, mode 0600, a unique
    name in the same directory), which is fsynced and then renamed over ``path``, and the directory is
    fsynced. No existing file is ever opened for writing, so whatever ``path`` was (a hard link to
    another file, a symbolic link, a stale temporary) nothing but the name is replaced. Every byte is
    written before the rename; a short or failed write publishes nothing and leaves no temporary.
    """

    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        try:
            write_all(descriptor, data)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    directory = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


@dataclass(frozen=True)
class Qualification:
    state: str
    head: int | None = None  # the qualified head H*, by position
    head_digest: str | None = None
    provisional: int | None = None  # the replica's single provisional successor of H*
    critical: tuple[str, ...] = ()  # integrity obligations with CRITICAL attention
    #: what a reader lacks: a chain of this ledger, a version it reads, or a statement it can judge (HR10, HR27, H7R3)
    missing: tuple[str, ...] = ()
    incident: IncidentVerdict | None = field(default=None, compare=False, repr=False)

    @property
    def current(self) -> bool:
        return self.state == "QUALIFIED"


def abandonments(entry: LedgerEntry) -> list[Mapping[str, Any]]:
    """The heads a recovery ``entry`` abandons. A loss and a resolution list them; a redesignation that leaves heads
    behind names them in the report its record references (§23.4, §23.8; A24; Phase H HR22)."""

    record = entry.lifecycle or {}
    if record.get("kind") in ("FORK_RESOLUTION", "LEDGER_LOSS"):
        fields = record.get("fields")
        named = fields.get("abandoned") if isinstance(fields, Mapping) else None
        # an entry of a version that is not read may be held, and hold anything here
        return [a for a in named if isinstance(a, Mapping) and isinstance(a.get("digest"), str)] \
            if isinstance(named, list) else []
    if record.get("kind") != "WITNESS_SET_REDESIGNATION":
        return []
    try:
        named = json.loads(entry.objects[record["refs"][0]["digest"]])["abandoned"]
        return [a for a in named if ABANDONED(a)]
    except (IndexError, KeyError, TypeError, ValueError, RecursionError):
        return []


def _abandoned(chain: Chain, through: int) -> frozenset[str]:
    """Entry digests the human-gated recovery records in the chain's first ``through + 1`` entries name as abandoned.

    Admission of those records is the caller's to establish: ``qualify`` reads them only inside a
    quorum-held prefix.
    """

    out = set()
    for entry in chain.entries[: through + 1]:
        out.update(a.get("digest", "") for a in abandonments(entry))
    return frozenset(out)


def qualify(
    chain: Chain,
    reports: Mapping[str, Sequence[Checkpoint] | None],
    model: WitnessModel,
    host_keys: Mapping[str, str],
    high_water: HighWaterMark | None = None,
    authoritative: bool = True,
    retired: bool = False,
    *,
    end: int | None = None,
    notices: bool = True,
) -> Qualification:
    """Classify the replica's chain against witness reports (catalogue §23.4). ``end`` is the position of the change that
    ends the range ``model`` is read in: nothing is taken as abandoned by it, or by what follows it (Phase H HR18). A
    record that has a notice is held only with it, except under the rule of ``/1`` receipts (``notices`` false)."""

    if chain.halt is not None:
        return Qualification("INTEGRITY_HALT")
    if retired:
        return Qualification("RETIRED")
    try:
        model.validate()
    except ValueError:
        return Qualification("UNQUALIFIED")  # quorums are meaningless over an unsound or malformed witness set
    # Quorums count the declared witness set only (§23.3): a report keyed by any other identity is no
    # response, however authentic the checkpoints it carries.
    declared = {w.id for w in model.witnesses}
    responders = {w: [c for c in cps if c.ledger_id == chain.ledger_id and c.authentic(host_keys)]
                  for w, cps in reports.items() if cps is not None and w in declared}
    if len(responders) < model.r:
        return Qualification("UNQUALIFIED")
    digests = chain.digests()
    top = len(digests) - 1
    seen = {(c.position, c.entry_digest) for cps in responders.values() for c in cps}
    with_notice = noticed(chain) if notices else frozenset()
    holders = {p: sum(1 for cps in responders.values() if any(
        c.position == p and c.entry_digest == digests[p] and (p not in with_notice or c.noted(host_keys)) for c in cps))
        for p in range(len(digests))}
    quorum_held = sorted((p for p, n in holders.items() if n >= model.q_a), reverse=True)

    def assess(through: int) -> tuple[str, int]:
        """The read under the abandonment that recovery records within the prefix through ``through`` admit.

        A recovery record counts only once it lies inside a quorum-held prefix (Review b341109 A-B11): a
        signed record in the replica's unwitnessed suffix is not admitted and abandons nothing. Returns
        ("OK", floor) or the failing state.
        """

        through = through if end is None else min(through, end - 1)
        abandoned = _abandoned(chain, through) if through >= 0 else frozenset()
        by_position: dict[int, set[str]] = {}
        for position, digest in seen:
            by_position.setdefault(position, set()).add(digest)
        for position, found in by_position.items():
            if len(found - abandoned) > 1:
                return "FORK", -1
            if position <= top and any(d != digests[position] and d not in abandoned for d in found):
                return "FORK", -1
        marks = [p for p, d in seen if d not in abandoned]
        retained = None  # the evaluator's own high-water mark: the last head it qualified (§23.4)
        if high_water is not None and high_water.entry_digest not in abandoned:
            if high_water.position <= top and digests[high_water.position] != high_water.entry_digest:
                return "FORK", -1
            retained = high_water.position
        if any(p > top for p in marks) or (retained is not None and retained > top):
            return ("ROLLBACK" if authoritative else "BEHIND"), -1
        # H* extends every checkpoint the evaluator observes and its own retained mark (§23.1, §23.4): an
        # observed checkpoint not yet held by an admission quorum withholds currentness until read repair;
        # it is never relabelled a provisional successor. The provisional successor is only the replica's
        # own entry beyond H* that no responder has shown a checkpoint for.
        return "OK", max(marks + ([retained] if retained is not None else []), default=-1)

    for head in quorum_held:  # the highest quorum-held prefix whose own recovery records explain every mark
        state, floor = assess(head)
        if state == "OK" and head >= floor:
            # §23.4's one exception: a recovery record appended over a provisional entry, not yet held (F61; A24 E17)
            over = top == head + 2 and is_recovery(chain.entries[top]) and not is_recovery(chain.entries[top - 1])
            critical = ("more than one entry beyond the qualified head",) if top > head + 1 and not over else ()
            provisional = head + 1 if top >= head + 1 else None
            return Qualification("QUALIFIED", head, digests[head], provisional, critical)
    state, _ = assess(quorum_held[0] if quorum_held else -1)
    return Qualification(state if state != "OK" else "UNQUALIFIED")


def segments(chain: Chain) -> list[tuple[int, WitnessModel | None]]:
    """The witness model in force per position (Phase F step 7e, reading F59): genesis's from position 0; each
    ``WITNESS_SET_REDESIGNATION`` in the readable chain, and each ``LEDGER_LOSS`` whose ``controls.witnesses``
    re-establishes a different set (F62), starts a segment at its own position, whose entry belongs to both segments.
    A model that does not parse is ``None``: nothing qualifies under it."""

    out: list[tuple[int, WitnessModel | None]] = []
    for entry in chain.entries[: chain.readable_through + 1]:
        lifecycle = entry.lifecycle
        kind = lifecycle.get("kind") if lifecycle else None
        try:
            if kind == "GENESIS" and entry.position == 0 or kind == "WITNESS_SET_REDESIGNATION" and out:
                raw = lifecycle["fields"]["witnesses"]
            elif kind == "LEDGER_LOSS" and out:
                raw = lifecycle["fields"]["controls"]["witnesses"]
            else:
                continue
            model = WitnessModel.from_json(raw)
        except (KeyError, TypeError, ValueError, AttributeError):
            model = None
        if kind == "LEDGER_LOSS" and model is not None and model == out[-1][1]:
            continue  # a loss re-establishing the same set starts no segment
        out.append((entry.position, model))
    return out


def deployment_shown(chain: Chain, held: Qualification, home: Path) -> dict[str, Any] | None:
    """The :func:`deployment` of the set in force at the qualified head, so never of a provisional one; None where no
    head is current (Phase H H3R12)."""

    if not held.current:
        return None
    model = next((model for start, model in reversed(segments(chain)) if start <= held.head), None)
    return None if model is None else deployment(model, home)


def noticed(chain: Chain) -> frozenset[int]:
    """The positions whose entry has a notice (Phase H HR17): every change of witness set, and a loss or a resolution
    whose scope names a set the chain does not put in force there, or cannot be read."""

    found = segments(chain)
    out = {start for start, _ in found[1:]}
    for entry in chain.entries[: chain.readable_through + 1]:
        if is_recovery(entry) and entry.position not in out and scope_refs(entry.lifecycle):
            own = next(model for start, model in reversed(found) if start <= entry.position)
            scope = scope_of(entry)
            if scope is None or any(model != own for model in scope.stages):
                out.add(entry.position)
    return frozenset(out)


def scope_of(entry: LedgerEntry) -> Scope | None:
    """The scope a recovery ``entry`` references, or None: it references none, or not one that can be read."""

    refs = scope_refs(entry.lifecycle)
    return Scope.decode(entry.objects[refs[0]]) if len(refs) == 1 and refs[0] in entry.objects else None


@dataclass(frozen=True)
class Stage:
    """A set that must hold an entry. An ``excused`` one need not give its read quorum: the record says that it did not
    answer, or that it is lost, and while that is so every one of its witnesses that answers must hold the entry."""

    model: WitnessModel
    excused: bool = False


def stages(chain: Chain, position: int) -> tuple[Stage, ...]:
    """The sets that must hold the entry at ``position``, in the one order they are written in (Phase H HR20; F59, F61):
    the set in force there; for a change, the old set and then the new one; for a record with a scope, what that says.
    None where one of them cannot be read: such an entry is written nowhere."""

    entry, found = chain.entries[position], segments(chain)
    at = max((i for i, (start, _) in enumerate(found) if start <= position), default=None)
    if at is None:
        return ()
    changes = at > 0 and found[at][0] == position
    models, lost, excused = [m for _, m in found[at - 1 if changes else at: at + 1]], (), ()
    if is_recovery(entry) and scope_refs(entry.lifecycle):
        scope = scope_of(entry)
        if scope is None:
            return ()
        models, lost = list(scope.stages), scope.lost
    if None in models:
        return ()
    if changes and entry.lifecycle["kind"] == "WITNESS_SET_REDESIGNATION":
        old = found[at - 1][1]
        excused = (old,) if old is not None and _unanswered(entry, old) else ()
    return tuple(Stage(m, m in lost or m in excused) for m in models)


def _unanswered(entry: LedgerEntry, old: WitnessModel) -> bool:
    """Whether the report a redesignation references shows fewer than ``r`` answers from the set it replaces (F60)."""

    try:
        report = json.loads(entry.objects[entry.lifecycle["refs"][0]["digest"]])
        answered = {(w["id"], w["kind"], w["location"]) for w in report["witnesses"] if w["checkpoints"] is not None}
    except (IndexError, KeyError, TypeError, ValueError, RecursionError):
        return False  # no report: nothing says that the old set did not answer
    return sum((w.id, w.kind, w.location) in answered for w in old.witnesses) < old.r


def lineage_witnesses(chain: Chain) -> list[WitnessSpec]:
    """Every witness any segment declares, each once: what a reader gathers responses from (F59). A witness is its
    whole ``WitnessSpec``: an identifier that names two locations is two witnesses (Phase H HR8)."""

    out: dict[WitnessSpec, None] = {}
    for _, model in segments(chain):
        if model is not None:
            out.update(dict.fromkeys(model.witnesses))
    return list(out)


def qualify_segments(
    chain: Chain,
    reports: Mapping[WitnessSpec, Sequence[Checkpoint] | None],
    host_keys: Mapping[str, str],
    high_water: HighWaterMark | None = None,
    authoritative: bool = True,
) -> Qualification:
    """The checkpoint rules alone, the verdict beneath a retirement (Phase H HR9), as :func:`_by_segments` says."""

    return _by_segments(chain, reports, host_keys, high_water, authoritative)


def _by_segments(chain: Chain, reports: Mapping[WitnessSpec, Sequence[Checkpoint] | None], host_keys: Mapping[str, str],
                 high_water: HighWaterMark | None, authoritative: bool = True, *, v1: bool = False) -> Qualification:
    """Qualify ``chain`` across its witness segments (reading F59), newest first, each under its own model and its own
    declared witnesses' reports. An older segment takes nothing as abandoned by the change that ends it, or after it, and
    a record that has a notice is held only with it (Phase H HR18; ``v1``: without either, as ``/1`` receipts were made).
    A later segment starting at ``p`` passes to the older one only when its holding from ``p`` is proved never admitted
    (§23.6's bound, ``h + m + f < q_a``, ``h`` counting its witnesses reporting an authentic checkpoint at ``p`` or later
    and ``m`` those not responding); the older segment then reads the redesignation as provisional, its result counting
    inside its range, up to but excluding ``p``. Otherwise the later segment's verdict is the answer, whatever it is:
    ``FORK`` and ``ROLLBACK`` included, and ``UNQUALIFIED`` when too few respond, so neither a denying witness nor an
    unreachable set lets an older set present a stale head (plan revisions 26-27, checks of c36b278e B1 and 3b6ebcc0 R1).
    Old witnesses are not read once it may be held."""

    if chain.halt is not None:
        return Qualification("INTEGRITY_HALT")
    found = segments(chain)
    if not found:
        return Qualification("UNQUALIFIED")
    for i in reversed(range(len(found))):
        start, model = found[i]
        if model is None:
            return Qualification("UNQUALIFIED")
        own = {w.id: reports[w] for w in model.witnesses if w in reports}  # one model's identifiers are distinct
        # when a newer segment was skipped, its start is the end of this one's range, whatever this segment is (review
        # ae5ab38 B1)
        end = found[i + 1][0] if i + 1 < len(found) else None
        verdict = qualify(chain, own, model, host_keys, high_water, authoritative, end=None if v1 else end,
                          notices=not v1)
        if i > 0:  # any checkpoint counts here, with its notice or without: nothing proves that it was never held
            responders = [cps for cps in own.values() if cps is not None]
            h = sum(1 for cps in responders if any(c.ledger_id == chain.ledger_id and c.position >= start
                                                   and c.authentic(host_keys) for c in cps))
            m = len({w.id for w in model.witnesses}) - len(responders)
            if loss_status(h, m, model.f, model.q_a) == "PROVED_NEVER_ADMITTED":
                continue  # proved never held from its start: the older segment reads the redesignation as provisional
        # this segment governs, FORK and ROLLBACK included
        if verdict.current and end is not None and verdict.head is not None and verdict.head >= end:
            # this set holds the next redesignation (or beyond), its successor does not: the redesignation is
            # provisional over the head before it
            digests = chain.digests()
            critical = ("more than one entry beyond the qualified head",) if len(digests) - 1 > end else ()
            return Qualification("QUALIFIED", end - 1, digests[end - 1], end, critical)
        return verdict
    return Qualification("UNQUALIFIED")


def host_keys(chain: Chain) -> dict[str, str]:
    """The Admission host keys of the chain's genesis trust roots."""

    fields = chain.genesis["fields"]
    return {k["id"]: k["public_key"] for k in fields["trust_roots"]["admission_keys"]}


def same_ledger(chain: Chain, pin: PinnedGenesis | None) -> bool:
    """Whether ``chain`` is not known to be another ledger's: it begins with the genesis entry this host pins, or no
    genesis is pinned, or it is empty (Phase H HR10)."""

    return pin is None or not chain.entries or chain.entries[0].digest == pin.digest


def readable_ledger(chain: Chain, pin: PinnedGenesis | None) -> bool:
    """Whether ``chain`` is this ledger's as far as this host can tell, with a genesis it can read."""

    return chain.genesis is not None and same_ledger(chain, pin)


def _halted(chain: Chain, pin: PinnedGenesis | None) -> bool:
    """Whether ``chain`` alone gives ``INTEGRITY_HALT``: it is halted, and not known to be another ledger's."""

    return chain.halt is not None and (same_ledger(chain, pin) or pin.digest is None)


def asked(chain: Chain, pin: PinnedGenesis | None) -> list[WitnessSpec]:
    """The witnesses a reader asks: every segment's; with no chain of this ledger to read, the pinned genesis's. None
    where the chain is halted: nothing a witness says, or fails to say, changes that state (HR9)."""

    if _halted(chain, pin):
        return []
    if readable_ledger(chain, pin):
        return lineage_witnesses(chain)
    return list(pin.witnesses) if pin is not None else []


def currentness(chain: Chain, reports: Mapping[WitnessSpec, Sequence[Checkpoint] | None],
                statements: Mapping[WitnessSpec, RetirementStatement | Unjudged | None],
                high_water: HighWaterMark | None = None, authoritative: bool = True,
                pin: PinnedGenesis | None = None) -> Qualification:
    """The ledger's qualification, composed once for every reader (Phase F step 8a, reading F65; Phase H HR9): from
    what the witnesses of :func:`asked` report and hold, the mark and the pinned genesis. In order: ``INTEGRITY_HALT``
    for any halt, genesis included; ``RETIRED`` when any response holds a statement that retires this ledger;
    ``UNQUALIFIED``, naming the file, when the statement of any of them cannot be judged (H7R3); then the checkpoint
    rules (:func:`qualify_segments`), under which no head at or past an entry of an unreadable version is current (HR27).
    Admission, the Interface and the Dispatcher all call it.

    With no chain of this ledger to read (none, no readable genesis, or one that begins with another genesis than the
    pinned one), the statement test runs from the pin alone, and ``UNQUALIFIED`` names what is missing (HR10)."""

    if _halted(chain, pin):
        return Qualification("INTEGRITY_HALT")
    witnesses = set(asked(chain, pin))
    held = [s for w, s in statements.items() if w in witnesses]
    unjudged = [s.at(w) for w, s in statements.items() if w in witnesses and isinstance(s, Unjudged)]
    if readable_ledger(chain, pin):
        keys = host_keys(chain)
        if any(retires(s, chain.ledger_id, keys) for s in held):
            return Qualification("RETIRED")
        if unjudged:
            return Qualification("UNQUALIFIED", missing=tuple(unjudged))
        held = qualify_segments(chain, reports, keys, high_water, authoritative)
        if held.current and held.head > chain.readable_through:  # §3.6: it ends current assertion at that position
            return Qualification("UNQUALIFIED", missing=(
                f"this SSDS does not read the schema version of entry {chain.unreadable}",))
        return held
    if pin is not None and any(retires(s, chain.ledger_id, pin.keys) for s in held):
        return Qualification("RETIRED")
    missing = ["no genesis is pinned"] if pin is None else list(pin.missing)
    if not same_ledger(chain, pin) and pin.digest is not None:
        missing.insert(0, f"the chain read begins with {chain.entries[0].digest}, not with the pinned genesis "
                          f"{pin.digest}")
    elif chain.genesis is None:
        missing.insert(0, "no readable genesis")
    return Qualification("UNQUALIFIED", missing=(*missing, *unjudged))


def loss_status(h: int, m: int, f: int, q_a: int) -> str:
    """An abandoned entry: proved never admitted iff ``h + m + f < q_a``; known admitted iff ``h >= q_a`` (§23.6)."""

    if h + m + f < q_a:
        return "PROVED_NEVER_ADMITTED"
    if h >= q_a:
        return "KNOWN_ADMITTED"
    return "POSSIBLY_ADMITTED"


__all__ = [
    "gate_qualification_receipt", "qualify_gate_receipt", "GATE_QUALIFICATION_FORMAT",
    "ABANDONED",  # the form of a head that a record abandons, for the recovery gate (``ledger.schema`` owns it)
    "Chain", "ChainRejected",  # what a reader of the ledger handles, for the Interface (``ledger.read`` owns them)
    "Checkpoint", "DEPLOYMENT_CLASSES", "FileWitness", "GitWitness", "HighWaterMark", "HighWaterStore", "Home", "HomeRefused",
    "LOCK_WAIT", "SETTLE_ATTEMPTS", "StateRefused", "exclusive",
    "Qualification", "RETIREMENT_DOMAIN", "RETIREMENT_FILE", "RetirementStatement",
    "STATES", "WitnessModel", "WitnessSpec", "checkpoint_body", "checkpoint_message", "loss_status",
    "deployment", "deployment_shown", "git_place", "witness_object",
    "asked", "currentness", "host_keys", "lineage_witnesses", "publish_private", "qualify", "qualify_segments",
    "PinnedGenesis", "readable_ledger", "retirement_held", "retires", "same_ledger",
    "abandonments", "scope_refs",
    "Notice", "RECOVERY_RECORDS", "SCOPE_FORMAT", "Scope", "Stage", "enclosing_repository", "is_recovery", "named_set",
    "SCOPE_FORMAT_UNREADABLE", "UNREADABLE",
    "noticed", "scope_of", "segments", "stages", "retirement_message",
    "retirement_verified", "write_all",
    "NOTICE_BOUND", "Unjudged", "WITNESS_FILE_BOUND", "read_whole",
    "quorum_sound",
    "HARDENED", "git_environment", "scratch_refusal",  # for every Git runner outside the ledger (H6R1, H6R3)
    # the home's resource limits (Phase G GR57, GR58)
    "APPEND_MARGIN", "OBJECT_MARGIN", "DEFAULT_CEILING_FRACTION", "DEFAULT_DISK_CAP", "DEFAULT_DISK_FLOOR", "DiskGate",
    "ResourceExhausted", "Settings", "blob_budget", "cgroup_limit", "check_disk", "check_memory", "configured_ceiling",
    "disk_gate", "home_size", "installed_memory", "memory_ceiling", "on_pressure", "reset_resources", "resident",
    "resource_settings", "suppressed",
]


# -- the SSDS home: where operator data lives (Manual §26.3, A7; Phase D threat boundary SD-59) -------------


class Home:
    """A project's operator data under the SSDS home (created on first write): the ledger repository, the
    witnesses and the high-water mark, and the check that guards the whole operator tree. Admission's own
    files (its key, the genesis workspace) are its subclass's (``admission.genesis.AdmissionHome``), so the
    Interface and the Dispatcher, which may import this module, reach none of them (§26.1-§26.2).

    One rule closes every way a path could be redirected out of the home: the
    home lies outside every repository and holds none but its own ledgers, and the
    operator tree a ledger uses (its ledger repository, witness, keys, genesis
    workspace and state, and the directories that hold them) contains no
    symbolic link at all, checked by :meth:`check` before any effect. The ledger
    id must be a unit identity (catalogue §1.1), every resolved path must stay
    inside the resolved home, and every write publishes a fresh file over the name
    (:func:`publish_private`), so no existing file object, a hard link
    included, is ever written through.
    The home itself may be reached through a link; nothing inside it may be one.
    A genesis creates its ledger repository afresh, so no pre-existing Git
    layout (internal links, alternates, configuration) is ever written through.
    """

    def __init__(self, root: Path) -> None:
        if not root.is_absolute():
            raise ValueError("the SSDS home is an absolute directory")
        self.root = root

    @staticmethod
    def check_ledger_id(ledger_id: str) -> None:
        if not is_unit(ledger_id):
            raise HomeRefused(f"{ledger_id!r} is not a ledger id: lowercase dot-separated segments of [a-z0-9_-]")

    def _inside(self, *parts: str) -> Path:
        path = self.root.joinpath(*parts)
        if not path.resolve().is_relative_to(self.root.resolve()):
            raise HomeRefused(f"{path} resolves outside the SSDS home {self.root}")
        return path

    def _file(self, *parts: str) -> Path:
        path = self._inside(*parts)
        if path.is_symlink():
            raise HomeRefused(f"{path} is a symbolic link; the SSDS home writes only its own files")
        return path

    def ledger_repository(self, ledger_id: str) -> Path:
        self.check_ledger_id(ledger_id)
        return self._inside("ledgers", f"{ledger_id}.git")

    @property
    def witness_root(self) -> Path:
        return self._inside("witness")

    def witness_directory(self, ledger_id: str) -> Path:
        self.check_ledger_id(ledger_id)
        return self._inside("witness", ledger_id)

    def high_water(self, ledger_id: str) -> HighWaterStore:
        self.check_ledger_id(ledger_id)
        self._file("state", ledger_id, "high-water.lock")
        return HighWaterStore(self._file("state", ledger_id, "high-water.json"))

    @contextlib.contextmanager
    def writer(self, ledger_id: str) -> Iterator[int]:
        """The writer's lock (Phase H HR6, S-14): held over every write that can admit something. It is taken before
        the mark's lock, never after, and once, by the outermost operation. It is the first write of a home, so it makes one
        that is not there, private from the start; one that is there keeps its mode (H6R6)."""

        self.check_ledger_id(ledger_id)
        path = self._file("state", ledger_id, "writer.lock")
        try:
            self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        except OSError as exc:
            raise StateRefused(f"the SSDS home {self.root} cannot be made: {exc.strerror}") from None
        with exclusive(path) as descriptor:
            yield descriptor

    def _pin(self, ledger_id: str) -> Path:
        self.check_ledger_id(ledger_id)
        return self._file("state", ledger_id, "genesis.json")

    def pinned(self, ledger_id: str) -> PinnedGenesis | None:
        """The genesis entry this host pins for the ledger, or None when none is pinned (Phase H HR10); one that cannot
        be read refuses and is never "none"."""

        path = self._pin(ledger_id)
        try:
            return PinnedGenesis.decode(path.read_bytes(), ledger_id)
        except FileNotFoundError:
            return None
        except OSError as exc:
            raise StateRefused(f"the pinned genesis {path} cannot be read: {exc.strerror}") from None

    def incident_directory(self, ledger_id: str) -> Path:
        self.check_ledger_id(ledger_id)
        return self.root / "state" / ledger_id / "incidents"

    def incident_files(self, directory: Path):
        """The name, byte digest and contents (or read failure) of each incident file, and the lapse marks."""

        mode = _mode(directory)
        if mode is None:
            return (), set()
        if not stat.S_ISDIR(mode):
            raise HomeRefused(f"{directory} is not an incident directory")
        files, marks = [], set()
        for path in _listing(directory):
            mode = _mode(path)
            if mode is not None and stat.S_ISDIR(mode):
                files.append((None, "subfolder in the incident directory"))
                continue
            if mode is not None and not stat.S_ISREG(mode):
                raise HomeRefused(f"{path} is not a regular incident file")
            if path.name.endswith(".lapsed") and is_file_digest(path.stem):
                marks.add(path.stem)
            elif not (path.name.startswith(".") and path.name.endswith(".tmp")):
                files.append((path, None))

        def contents():
            for path, reason in files:
                if path is None:
                    yield None, None, reason
                    continue
                try:
                    data = read_whole(path, JSON_BYTES)
                except OSError as why:
                    if why.errno == errno.EFBIG:
                        try:
                            descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                            with os.fdopen(descriptor, "rb") as stream:
                                if stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                                    yield path.name, digest, "incident file exceeds the JSON bound"
                                    continue
                        except OSError:
                            pass
                    yield path.name, None, "incident file cannot be read"
                else:
                    yield path.name, hashlib.sha256(data).hexdigest(), data

        return contents(), marks

    def incident_prefix(self, chain: Chain, held: Qualification, reports: Mapping, statements: Mapping,
                        seen: HighWaterMark | None, pin: PinnedGenesis | None) -> tuple:
        """The admitted entries for an incident, and whether retirement is held at quorum."""

        head, complete = held.head if held.current else None, False
        if held.state == "RETIRED" and readable_ledger(chain, pin):
            keys = host_keys(chain)
            beneath = qualify_segments(chain, reports or {}, keys, seen)
            if beneath.current and beneath.head <= chain.readable_through:
                head = beneath.head
                prefix = replace(chain, entries=chain.entries[: head + 1])
                model = segments(prefix)[-1][1]
                if model is not None:
                    bodies = Counter(canonical_json(s.body) for w, s in dict(statements).items()
                                     if w in model.witnesses and retires(s, chain.ledger_id, keys))
                    complete = max(bodies.values(), default=0) >= model.q_a
        return (chain.entries[: head + 1] if head is not None else None), complete

    def incident_verdict(self, chain: Chain, held: Qualification, trust_roots: Callable,
                         reports: Mapping = (), statements: Mapping = (), *, pin: PinnedGenesis | None = None,
                         directory: Path | None = None) -> IncidentVerdict | None:
        """The files as seen at this qualification. A qualifying caller reads it under the mark's lock."""

        directory = directory or self.incident_directory(chain.ledger_id)
        if _mode(directory) is None:
            return None
        files, marks = self.incident_files(directory)
        genesis = chain.entries[0].digest if readable_ledger(chain, pin) else pin.digest if pin else None
        seen = self.high_water(chain.ledger_id).get() if held.state == "RETIRED" else None
        admitted, complete = self.incident_prefix(chain, held, reports, statements, seen, pin)
        return incident_verdict(((d, data) for _, d, data in files), marks, chain.ledger_id, genesis,
                                admitted, trust_roots, retired=held.state == "RETIRED", retirement_complete=complete)

    def publish_incident(self, ledger_id: str, digest: str, data: bytes) -> None:
        """Publish one signed file. Sync the folder's parent on retry too, in case the first sync failed."""

        directory = self.incident_directory(ledger_id)
        directory.mkdir(mode=0o700, exist_ok=True)
        descriptor = os.open(directory.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        publish_private(directory / (digest + ".json"), data)

    def settle(self, ledger_id: str, chain: Chain, seen: HighWaterMark | None, held: Qualification,
               trust_roots: Callable | None = None, reports: Mapping = (), statements: Mapping = (),
               pin: PinnedGenesis | None = None) -> bool | IncidentVerdict:
        """Keep a current head and any newly lapsed closings before presenting it. False asks for another look.
        With incident files the successful result includes their verdict; otherwise it is True."""

        repository, store = self.ledger_repository(ledger_id), self.high_water(ledger_id)
        end = chain.entries[-1].commit if chain.entries else None
        directory = self.incident_directory(ledger_id)
        present = _mode(directory) is not None
        verdict = None

        def unmoved() -> bool:
            return ledger_head(repository, ledger_id) == end

        def incidents() -> None:
            nonlocal verdict
            if trust_roots is None:
                raise StateRefused("incident files require the ledger's trust roots")
            verdict = self.incident_verdict(chain, held, trust_roots, reports, statements, pin=pin, directory=directory)
            if not held.current or verdict is None:
                return
            for digest in verdict.lapses:  # marks were read under this lock
                mark = directory / (digest + ".lapsed")
                try:
                    publish_private(mark, b"")
                except OSError as exc:
                    try:
                        mark.unlink(missing_ok=True)
                    except OSError as cleanup:
                        raise StateRefused(f"the failed lapse mark {mark} cannot be removed: {cleanup.strerror}") from None
                    raise StateRefused(f"the lapse mark {mark} cannot be written: {exc.strerror}") from None

        if held.current and held.head is not None and held.head_digest is not None:
            path = self._pin(ledger_id)

            def keep_pin() -> None:  # written once and never replaced: under the mark's lock, asked again there
                if os.path.lexists(path):
                    return
                try:
                    publish_private(path, PinnedGenesis.encode(chain.entries[0]))
                except OSError as exc:
                    raise StateRefused(f"the genesis {path} cannot be pinned: {exc.strerror}") from None

            kept = store.advance(seen, HighWaterMark(held.head, held.head_digest), unmoved,
                                 None if os.path.lexists(path) else keep_pin, incidents if present else None)
            return (verdict or True) if kept else False
        if present:
            incidents()
        return (verdict or True) if store.get() == seen and unmoved() else False

    def operator_tree(self, ledger_id: str) -> tuple[Path, ...]:
        """Every directory tree this ledger's operator data lives in."""

        self.check_ledger_id(ledger_id)
        return (self.root / "ledgers" / f"{ledger_id}.git", self.root / "witness", self.root / "keys" / "admission",
                self.root / "keys" / "dispatcher", self.root / "genesis" / ledger_id, self.root / "state" / ledger_id)

    def outside_repositories(self) -> None:
        """The resolved home lies outside every repository (SD-56, Manual §26.3): no ancestor, nor the home
        itself, is a Git worktree (holds ``.git``) or a bare repository (``HEAD``, ``objects/``, ``refs/``)."""

        directory = enclosing_repository(self.root.resolve())
        if directory is not None:
            raise HomeRefused(f"the SSDS home {self.root} lies inside the repository at {directory}; "
                              "set SSDS_HOME to a directory outside every repository")

    def check(self, ledger_id: str) -> None:
        """Refuse before any filesystem effect: the home outside every repository, no link anywhere in this
        ledger's operator tree, every path inside.

        A tree is certified only as far as it was read (Review df911c0 A-B12): every directory of the
        operator tree is listed and every entry classified as a directory or a regular file; a directory
        that cannot be listed, an entry that cannot be examined, or an entry of any other kind refuses.
        """

        self.outside_repositories()
        ledger = self.root / "ledgers" / f"{ledger_id}.git"
        for top in self.operator_tree(ledger_id):
            relative = top.relative_to(self.root).parts
            for depth in range(1, len(relative) + 1):  # the directories that hold it
                component = self.root.joinpath(*relative[:depth])
                mode = _mode(component)
                if mode is None:
                    break
                if stat.S_ISLNK(mode):
                    raise HomeRefused(f"{component} is a symbolic link; nothing inside the SSDS home may be one")
                if not stat.S_ISDIR(mode):
                    raise HomeRefused(f"{component} is not a directory; the SSDS home keeps its operator data there")
                if component != ledger and _is_repository(component):
                    raise HomeRefused(f"{component} is a repository; the SSDS home holds none but its ledgers")
            else:  # the whole path is present: read the tree under it whole
                pending = [top]
                while pending:
                    here = pending.pop()
                    if here != ledger and _is_repository(here):  # Review b341109 A-B12: a nested repository
                        raise HomeRefused(f"{here} is a repository; the SSDS home holds none but its ledgers")
                    for path in _listing(here):
                        mode = _mode(path)
                        if mode is None:
                            raise HomeRefused(f"{path} vanished while the SSDS home was read")
                        if stat.S_ISLNK(mode):
                            raise HomeRefused(f"{path} is a symbolic link; nothing inside the SSDS home may be one")
                        if stat.S_ISDIR(mode):
                            pending.append(path)
                        elif not stat.S_ISREG(mode):
                            raise HomeRefused(f"{path} is neither a file nor a directory; the SSDS home holds "
                                              "only its own files")
        self._check_paths(ledger_id)

    def _check_paths(self, ledger_id: str) -> None:
        """Every path this home names for the ledger resolves inside it."""

        self.ledger_repository(ledger_id), self.witness_root, self.witness_directory(ledger_id)
        self.high_water(ledger_id), self._pin(ledger_id)
        self._file("state", ledger_id, "writer.lock")


def _mode(path: Path) -> int | None:
    """The ``lstat`` mode of ``path``, or ``None`` when nothing is there; any other failure refuses."""

    try:
        return os.lstat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as exc:
        raise HomeRefused(f"{path} cannot be examined ({exc.strerror}); the SSDS home certifies only what it reads"
                          ) from None


def _listing(directory: Path) -> list[Path]:
    """Every entry of ``directory``; a directory that cannot be listed whole refuses."""

    try:
        with os.scandir(directory) as entries:
            return sorted(directory / entry.name for entry in entries)
    except OSError as exc:
        raise HomeRefused(f"{directory} cannot be listed ({exc.strerror}); the SSDS home certifies only what it "
                          "reads") from None


def enclosing_repository(resolved: Path) -> Path | None:
    """The repository the ``resolved`` path is or lies in, if any."""

    return next((directory for directory in (resolved, *resolved.parents) if _is_repository(directory)), None)


def _is_repository(directory: Path) -> bool:
    """A Git worktree or a bare repository at ``directory``.

    A worktree has a ``.git`` file (a ``gitdir:`` pointer) or a ``.git`` directory that is a Git directory
    (``HEAD`` inside); a bare repository has ``HEAD``, ``objects/`` and ``refs/``. An empty ``.git``
    directory is not a repository. A marker that cannot be examined refuses rather than counting as absent.
    """

    marker = _mode(directory / ".git")
    if marker is not None and not stat.S_ISDIR(marker):
        return True
    if marker is not None and _mode(directory / ".git" / "HEAD") is not None:
        return True
    head, objects, refs = (_mode(directory / name) for name in ("HEAD", "objects", "refs"))
    return (head is not None and not stat.S_ISDIR(head)
            and all(m is not None and (stat.S_ISDIR(m) or stat.S_ISLNK(m)) for m in (objects, refs)))


def git_place(repo: Path, *args: str) -> Path | None:
    """The one path that ``git rev-parse`` gives for ``args`` in ``repo``, resolved; None where it gives none. A Git
    process that cannot run, or does not end, raises ``OSError``."""

    try:
        found = subprocess.run(["git", *HARDENED, "-C", str(repo), "rev-parse", "--path-format=absolute",  # noqa: S603
                                *args], capture_output=True, check=False, env=git_environment(), timeout=60)
    except subprocess.TimeoutExpired as why:
        raise TimeoutError(str(why)) from None
    path = os.fsdecode(found.stdout.removesuffix(b"\n"))
    return Path(path).resolve() if found.returncode == 0 and path else None


def scratch_refusal(scratch: Path, governed: Path) -> str | None:
    """What a writer into the ``scratch`` repository must refuse, or None: a write there could land in the ``governed``
    product repository (Phase F F70; gate-lift R64, R109; Phase H H6R3).

    The writers write objects, refs under ``refs/`` and their reflogs, all in a repository's common directory: the main
    worktree's in the folders of those names, a linked worktree's own refs and reflog under ``worktrees``. Those folders may hold no symbolic link, the structural rule of :class:`Home`, and the common directory and every place of
    the product lie apart. A mount is not seen. A Git process that cannot run raises."""

    common, git_dir = git_place(scratch, "--git-common-dir"), git_place(scratch, "--git-dir")
    product = git_place(governed, "--git-common-dir")
    if common is None or git_dir is None or product is None:
        return f"{governed if product is None else scratch}: no Git repository"
    written = ("objects", "refs", "logs", "worktrees")
    for place in (product, git_place(governed, "--show-toplevel"), *((product / name).resolve() for name in written)):
        if place is not None and (common.is_relative_to(place) or place.is_relative_to(common)):
            return f"the governed product repository: {common} is not apart from {place}"
    into = "a scratch repository whose writes could reach the governed product repository"
    if git_dir != common and git_dir.parent != common / "worktrees":
        return f"{into}: {git_dir} is no worktree of its common directory {common}"
    pending = [path for path in (common / name for name in written) if os.path.lexists(path)]
    for path in pending:
        if path.is_symlink():
            return f"{into}: {path} is a symbolic link"
    while pending:
        folder = pending.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.is_symlink():
                        return f"{into}: {entry.path} is a symbolic link"
                    if entry.is_dir(follow_symlinks=False):
                        pending.append(Path(entry.path))
        except FileNotFoundError:  # gone since it was listed, as a push's own folder is when it ends
            continue
        except OSError as why:
            return f"{into}: {folder} cannot be listed ({why.strerror})"
    return None


class HomeRefused(ValueError):
    """An input that would place operator data outside the SSDS home."""


class StateRefused(HomeRefused):
    """The home's own state cannot be read, locked or kept now: its caller presents nothing as current and appends
    nothing (Phase H HR6)."""


GATE_QUALIFICATION_FORMAT = 'ssds-gate-qualification/1'


def gate_qualification_receipt(reports, statements, high_water) -> dict | None:
    """Retain the exact inputs to currentness, without a second witness read. The closed ``/1`` format names a witness
    by its identifier alone, so where one identifier names two witnesses there is no receipt (Phase H HR8)."""
    if any(len({w.id for w in found}) != len(found) for found in (reports, statements)):
        return None
    return {'format': GATE_QUALIFICATION_FORMAT,
            'reports': {w.id: None if value is None else [c.to_json() for c in value]
                        for w, value in sorted(reports.items(), key=lambda item: item[0].id)},
            'statements': {w.id: None if value is None else value.to_json()
                           for w, value in sorted(statements.items(), key=lambda item: item[0].id)},
            'high_water': None if high_water is None else
                          {'position': high_water.position, 'entry_digest': high_water.entry_digest}}


def _qualify_v1(chain: Chain, reports: Mapping[str, Any], statements: Mapping[str, Any],
                high_water: HighWaterMark | None) -> Qualification:
    """The rule ``/1`` receipts were made under, so that a kept one gives the answer it always gave (Phase H HR8):
    each report given to every witness of its identifier, and ``RETIRED`` only from ``q_a`` matching statements at the
    set in force that also match the chain, and the checkpoints alone, without Phase H HR18. No live reader uses it."""

    if chain.genesis is None:
        return Qualification("UNQUALIFIED")
    found = [m for _, m in segments(chain)]
    model = found[-1] if found and found[-1] is not None else \
        WitnessModel.from_json(chain.genesis["fields"]["witnesses"])
    keys = host_keys(chain)
    if chain.halt is None and retirement_held([statements[w.id] for w in model.witnesses if w.id in statements],
                                              model.q_a, chain.ledger_id, keys, chain):
        return Qualification("RETIRED")
    return _by_segments(chain, {w: reports[w.id] for w in lineage_witnesses(chain)}, keys, high_water, v1=True)


def qualify_gate_receipt(chain: Chain, receipt: dict, position: int, digest: str) -> Qualification:
    """Replay a retained, closed /1 receipt under the rule it was made under."""
    try:
        if type(position) is not int or not 0 <= position <= chain.readable_through \
                or chain.entries[position].digest != digest:
            raise ValueError('receipt rendering position differs from the readable chain')
        chain = replace(chain, entries=chain.entries[:position + 1],
                        halt=chain.halt if chain.halt is not None and chain.halt <= position else None,
                        unreadable=chain.unreadable if chain.unreadable is not None and chain.unreadable <= position else None)
        if not isinstance(receipt, dict) or set(receipt) != {'format', 'reports', 'statements', 'high_water'} \
                or receipt['format'] != GATE_QUALIFICATION_FORMAT:
            raise ValueError('unrecognized gate qualification receipt')
        reports, statements = receipt['reports'], receipt['statements']
        witnesses = {w.id for w in lineage_witnesses(chain)}
        if not isinstance(reports, dict) or not isinstance(statements, dict) \
                or set(reports) != witnesses or set(statements) != witnesses:
            raise ValueError('gate qualification receipt must name the witness segment')
        for values in reports.values():
            if values is not None and (not isinstance(values, list) or any(
                    not isinstance(c, dict) or set(c) != {'ledger_id', 'position', 'entry_digest',
                    'entry_commit', 'host_key_id', 'signature'} or type(c['position']) is not int
                    for c in values)):
                raise ValueError('malformed retained checkpoints')
        mark = receipt['high_water']
        if mark is not None and (not isinstance(mark, dict) or set(mark) != {'position', 'entry_digest'}
                                 or type(mark['position']) is not int or mark['position'] < 0):
            raise ValueError('malformed retained high-water mark')
        result = _qualify_v1(chain,
            {key: None if value is None else [Checkpoint.from_json(c) for c in value]
             for key, value in reports.items()},
            {key: None if value is None else RetirementStatement.from_json(value)
             for key, value in statements.items()},
            None if mark is None else HighWaterMark(mark['position'], mark['entry_digest']))
        if not result.current or result.head != position or result.head_digest != digest:
            raise ValueError('receipt does not qualify the named rendering head')
        return result
    except (KeyError, TypeError, AttributeError, OverflowError) as error:
        raise ValueError('malformed retained qualification receipt') from error


# The SSDS home's resource limits (Phase G GR57, GR58), re-exported as this component's public face; see resources.py.
from .resources import (APPEND_MARGIN, OBJECT_MARGIN, DEFAULT_CEILING_FRACTION, DEFAULT_DISK_CAP,  # noqa: E402
                        DEFAULT_DISK_FLOOR,
                        DiskGate, ResourceExhausted, Settings, blob_budget, cgroup_limit, check_disk, check_memory,
                        configured_ceiling, disk_gate, home_size, installed_memory, memory_ceiling, on_pressure,
                        reset as reset_resources, resident, settings as resource_settings, suppressed)
