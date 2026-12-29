"""The verdict of a ledger's private incident files (Manual §24.2)."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import Any

from ssds.core.api.v1 import canonical_json

from .qualification import IncidentVerdict, decode_json
from .read import LedgerEntry
from .schema import TIMESTAMP_RE, is_digest, is_int, is_unit, list_of, one_of, optional, shape
from .signatures import verify_sshsig

INCIDENT_DOMAIN = b"ssds incident v1\n"
INCIDENT_NAMESPACE = "ssds-incident"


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
_ENVELOPE = shape({"body": lambda v: _OPEN(v) or _CLOSE(v), "signature": lambda v: isinstance(v, str)})


def _record(data: bytes) -> tuple[dict, str] | None:
    try:
        value = decode_json(data)
        if not _ENVELOPE(value) or canonical_json(value) != data:
            return None
    except (ValueError, RecursionError):
        return None
    body = value["body"]
    if body["incident"] == "CLOSE" and len(set(body["replaces"])) != len(body["replaces"]):
        return None
    return body, value["signature"]


def incident_verdict(files: Iterable[tuple[str | None, bytes | str]], marks: set[str], ledger_id: str,
                     genesis: str | None, admitted: Sequence[LedgerEntry] | None,
                     trust_roots: Callable[[Sequence[LedgerEntry]], Any], *,
                     retired: bool = False, retirement_complete: bool = False) -> IncidentVerdict:
    """Judge the bytes and read failures of one look. Without an admitted prefix, a closing can only tentatively hold."""

    def at(identity: dict) -> LedgerEntry | None:
        p = identity["position"]
        if admitted is not None and p < len(admitted) and admitted[p].digest == identity["digest"]:
            return admitted[p]
        return None

    compromised = trust_roots(admitted).compromised_humans if admitted else {}
    humans: dict[int, dict[str, str]] = {}

    def signed(anchor: LedgerEntry, body: dict, signature: str) -> bool:
        p = anchor.position
        if p not in humans:
            humans[p] = trust_roots(admitted[: p + 1]).humans
        key = humans[p].get(body["actor"])
        return key is not None and verify_sshsig(key, INCIDENT_DOMAIN + canonical_json(body), signature,
                                                namespace=INCIDENT_NAMESPACE)

    records, opens, holding, reasons, lapses, unreadable = {}, set(), {}, {}, [], []
    for digest, data in files:
        if isinstance(data, str):
            if digest is None:
                unreadable.append((None, data))
            else:
                reasons[digest] = data
            continue
        parsed = _record(data)
        if parsed is None:
            reasons[digest] = "damaged incident file"
            continue
        body, signature = parsed
        records[digest] = (body, signature)

    for digest, (body, signature) in records.items():
        anchor = at(body["entry"])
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

        outcome, reference = body["outcome"], body["record"]
        record = at(reference) if reference is not None else None
        kind = {"ROTATED": "REDACTION_NOTICE", "RETIRED": "LINEAGE_RETIREMENT"}.get(outcome)
        record_ok = (outcome != "RETIRED" if reference is None else
                     kind is not None and record is not None and record.position <= body["entry"]["position"]
                     and (record.lifecycle or {}).get("kind") == kind)
        accounted = bool(body["account"]) or outcome != "ERROR" and body["document"] is not None
        if admitted is None or (anchor is not None and record_ok and accounted and body["actor"] not in compromised
                                and signed(anchor, body, signature)):
            if admitted is not None and outcome == "ROTATED":
                opening = records.get(body["opening"])
                if opening is not None and opening[0]["incident"] == "OPEN":
                    exposed = set(opening[0]["exposed"])
                    stored = {d for e in admitted[: anchor.position + 1] for d in e.objects if d in exposed}
                    noticed = set(record.lifecycle["fields"]["objects"]) if record is not None else set()
                    if not stored <= noticed:
                        reasons[digest] = "closing omits exposed objects from its redaction notice"
                        lapses.append(digest)
                        continue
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
        message = "whether an incident is open cannot be told now"
    else:
        message = None
    return IncidentVerdict(open_files, tuple(lapses), message)
