"""The verdict of a ledger's private incident files (Manual §24.2)."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import Any

from ssds.core.api.v1 import canonical_json

from .read import LedgerEntry
from .schema import TIMESTAMP_RE, is_digest, is_int, is_unit, list_of, one_of, optional, shape
from .signatures import verify_sshsig

INCIDENT_DOMAIN = b"ssds incident v1\n"
INCIDENT_NAMESPACE = "ssds-incident"



INCIDENT_UNCERTAIN = "whether an incident is open cannot be told now"


@dataclass(frozen=True)
class IncidentVerdict:
    """The open files, the first lapse marks owed, and the line for a reader."""

    open_files: tuple[tuple[str | None, str], ...]
    lapses: tuple[str, ...]
    message: str | None

    @property
    def view(self) -> dict[str, Any] | None:
        if self.message is None:
            return None
        return {"message": self.message, "files": [{"digest": digest, "reason": reason}
                                                   for digest, reason in self.open_files]}


def is_file_digest(value: Any) -> bool:
    return isinstance(value, str) and is_digest("sha256:" + value)


_ENTRY = shape({"position": is_int, "digest": is_digest})
_COMMON = {"ledger_id": is_unit, "genesis_digest": is_digest, "entry": _ENTRY,
           "actor": lambda v: isinstance(v, str) and bool(v),
           "recorded_at": lambda v: isinstance(v, str) and bool(TIMESTAMP_RE.fullmatch(v))}
_TEXTS = list_of(lambda v: isinstance(v, str))
_OPEN = shape({**_COMMON, "incident": one_of("OPEN"), "exposed": lambda v: _TEXTS(v) and bool(v)})
_CLOSE = shape({**_COMMON, "incident": one_of("CLOSE"), "opening": is_file_digest, "replaces": list_of(is_file_digest),
                "outcome": one_of("ROTATED", "RETIRED", "ERROR"), "record": optional(_ENTRY), "account": _TEXTS,
                "document": optional(is_digest)})


def incident_body(body: Any) -> bool:
    """The closed body grammar shared by intake and verdict."""

    return _OPEN(body) or (_CLOSE(body) and len(set(body["replaces"])) == len(body["replaces"]))


def incident_message(body: dict) -> bytes:
    return INCIDENT_DOMAIN + canonical_json(body)


def incident_signature(body: dict, signature: str, humans: dict[str, str]) -> bool:
    key = humans.get(body["actor"])
    return key is not None and verify_sshsig(key, incident_message(body), signature, namespace=INCIDENT_NAMESPACE)


def incident_entry(entries: Sequence[LedgerEntry] | None, identity: dict) -> LedgerEntry | None:
    p = identity["position"]
    if entries is not None and p < len(entries) and entries[p].digest == identity["digest"]:
        return entries[p]
    return None


def closing_record(body: dict, entries: Sequence[LedgerEntry] | None) -> bool:
    outcome, reference = body["outcome"], body["record"]
    if reference is None:
        return outcome != "RETIRED"
    record = incident_entry(entries, reference)
    kind = {"ROTATED": "REDACTION_NOTICE", "RETIRED": "LINEAGE_RETIREMENT"}.get(outcome)
    return (kind is not None and record is not None and record.position <= body["entry"]["position"]
            and (record.lifecycle or {}).get("kind") == kind)


_ENVELOPE = shape({"body": incident_body, "signature": lambda v: isinstance(v, str)})


def incident_record(data: bytes | str) -> tuple[dict, str] | None:
    from .qualification import decode_json

    if isinstance(data, str):
        return None
    try:
        value = decode_json(data)
        if not _ENVELOPE(value) or canonical_json(value) != data:
            return None
    except (ValueError, RecursionError):
        return None
    return value["body"], value["signature"]


def incident_verdict(files: Iterable[tuple[str | None, bytes | str]], marks: set[str], ledger_id: str,
                     genesis: str | None, admitted: Sequence[LedgerEntry] | None,
                     trust_roots: Callable[[Sequence[LedgerEntry]], Any], *,
                     retired: bool = False, retirement_complete: bool = False) -> IncidentVerdict:
    """Judge the bytes and read failures of one look. Without an admitted prefix, a closing can only tentatively hold."""

    compromised = trust_roots(admitted).compromised_humans if admitted else {}
    humans: dict[int, dict[str, str]] = {}

    def signed(anchor: LedgerEntry, body: dict, signature: str) -> bool:
        p = anchor.position
        if p not in humans:
            humans[p] = trust_roots(admitted[: p + 1]).humans
        return incident_signature(body, signature, humans[p])

    records, opens, holding, reasons, lapses, unreadable = {}, set(), {}, {}, [], []
    for digest, data in files:
        if isinstance(data, str):
            if digest is None:
                unreadable.append((None, data))
            else:
                reasons[digest] = data
            continue
        parsed = incident_record(data)
        if parsed is None:
            reasons[digest] = "damaged incident file"
            continue
        body, signature = parsed
        records[digest] = (body, signature)

    for digest, (body, signature) in records.items():
        anchor = incident_entry(admitted, body["entry"])
        local = body["ledger_id"] == ledger_id and body["genesis_digest"] == genesis
        if body["incident"] == "OPEN":
            intact = anchor is None or signed(anchor, body, signature)
            if intact:
                opens.add(digest)
            reasons[digest] = ("incident opening" if local and intact else
                               "foreign incident file" if not local else "opening signature does not verify")
            continue
        if not local:
            reasons[digest] = "foreign incident file"
            continue
        if digest in marks:
            reasons[digest] = "closing has lapsed"
            continue

        if admitted is None or (anchor is not None and closing_record(body, admitted)
                                and body["actor"] not in compromised and signed(anchor, body, signature)):
            holding[digest] = body
        else:
            reasons[digest] = "closing does not hold at the admitted head"
            lapses.append(digest)

    covered = set(holding)
    for body in holding.values():
        for digest in (body["opening"], *body["replaces"]):
            replaced = records[digest][0] if digest in records else None
            if replaced is not None and replaced["incident"] == "CLOSE":
                if (digest in holding or replaced["ledger_id"] != ledger_id or replaced["genesis_digest"] != genesis
                        or replaced["opening"] != body["opening"]):
                    continue
            if digest in opens and digest != body["opening"]:
                continue
            covered.add(digest)
    open_files = tuple((digest, reason) for digest, reason in reasons.items() if digest not in covered) + tuple(unreadable)
    if retirement_complete:
        message = None
    elif retired and (open_files or admitted is None and holding):
        message = "the end of the incident halt cannot be told now"
    elif open_files:
        message = "an incident is open"
    elif admitted is None and holding:
        message = INCIDENT_UNCERTAIN
    else:
        message = None
    return IncidentVerdict(open_files, tuple(lapses), message)
