"""Trust roots in force at a position (Manual §25.2; catalogue §25.2): Dispatcher issue keys, designated runner keys
and human keys.

Read from the ledger alone: the genesis trust roots, then each admitted ``KEY_LIFECYCLE`` record in order. A
retired issue key keeps the envelopes its retirement lists verifiable for never-lost records (§8.3 step 3); a key
declared compromised is untrusted for envelopes it signed from the named position on. A runner key (an external
custody runner's custody identity included) authenticates runner observations while in force; once retired, rotated
away or declared compromised it authenticates nothing more (Phase F step 9a, readings F76-F77).
Human compromise cutoffs are also retained for legacy-release applicability (L8i).

Every action names its key by ``key.id``, and a rotation names the key it replaces by ``key.retires``, for every role
(Review e6ac009 B6). The reading is total: Admission admits only well-formed lifecycle records, and a stored value
this reader cannot read changes no trust root rather than raising (Manual §25.4).
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from ssds.ledger.read import human_key_id


@dataclass(frozen=True)
class TrustRoots:
    issue: dict[str, str] = field(default_factory=dict)  # issue key id -> Ed25519 public key (hex), in force
    retired: dict[str, tuple[str, frozenset[str]]] = field(default_factory=dict)  # id -> (public key, outstanding)
    compromised: dict[str, int] = field(default_factory=dict)  # id -> the position its signatures are untrusted from
    humans: dict[str, str] = field(default_factory=dict)  # actor id (human:SHA256:...) -> OpenSSH public key line
    former_humans: frozenset[str] = frozenset()  # human key ids retired, rotated away or compromised
    retired_at: dict[str, int] = field(default_factory=dict)  # retired issue key id -> the position retiring it
    runners: dict[str, str] = field(default_factory=dict)  # runner key id -> Ed25519 public key (hex), in force
    former_runners: frozenset[str] = frozenset()  # runner key ids retired, rotated away or compromised
    compromised_humans: dict[str, int] = field(default_factory=dict)  # release applicability only


def _human(public: Any) -> str | None:
    try:
        return human_key_id(public) if isinstance(public, str) else None
    except Exception:  # a malformed line is no key
        return None


def _keys(value: Any) -> list[Mapping[str, Any]]:
    return [k for k in value if isinstance(k, Mapping)] if isinstance(value, list) else []


def trust_roots(entries) -> TrustRoots:
    """The trust roots after the given admitted entries (positions 0 to n)."""

    issue: dict[str, str] = {}
    retired: dict[str, tuple[str, frozenset[str]]] = {}
    compromised: dict[str, int] = {}
    humans: dict[str, str] = {}
    former: set[str] = set()
    retired_at: dict[str, int] = {}
    runners: dict[str, str] = {}
    former_runners: set[str] = set()
    compromised_humans: dict[str, int] = {}
    for item in entries:
        lifecycle = item.entry.get("lifecycle")
        fields = lifecycle.get("fields") if isinstance(lifecycle, Mapping) else None
        if not isinstance(fields, Mapping):
            continue
        if lifecycle.get("kind") == "GENESIS":
            roots = fields.get("trust_roots") if isinstance(fields.get("trust_roots"), Mapping) else {}
            for key in _keys(roots.get("dispatcher_keys")):
                if isinstance(key.get("id"), str) and isinstance(key.get("public_key"), str):
                    issue[key["id"]] = key["public_key"]
            for key in _keys(roots.get("runner_keys")):
                if isinstance(key.get("id"), str) and isinstance(key.get("public_key"), str):
                    runners[key["id"]] = key["public_key"]
            for key in _keys(roots.get("human_keys")):
                if (hid := _human(key.get("public_key"))) is not None:
                    humans[hid] = key["public_key"]
            continue
        key, action = fields.get("key"), fields.get("action")
        if lifecycle.get("kind") != "KEY_LIFECYCLE" or not isinstance(key, Mapping):
            continue
        kid, public, gone = key.get("id"), key.get("public_key"), key.get("retires")
        if not isinstance(kid, str) or not isinstance(public, str):
            continue
        if key.get("role") == "ISSUE":
            if action in ("REGISTER", "ROTATE"):
                issue[kid] = public
            old = kid if action == "RETIRE" else gone if action == "ROTATE" else None
            if isinstance(old, str) and old in issue:
                outstanding = fields.get("outstanding")
                listed = frozenset(d for d in outstanding if isinstance(d, str)) if isinstance(outstanding, list) else frozenset()
                retired[old] = (issue.pop(old), listed)
                retired_at[old] = item.position
            if action == "COMPROMISED":
                start = fields.get("from_position", item.position)
                start = start if isinstance(start, int) and not isinstance(start, bool) else 0
                compromised[kid] = min(start, compromised.get(kid, start))  # never relaxed (re-check a71cca2 N1)
        elif key.get("role") == "RUNNER":
            if action in ("REGISTER", "ROTATE"):
                runners[kid] = public
            old = kid if action in ("RETIRE", "COMPROMISED") else gone if action == "ROTATE" else None
            if isinstance(old, str) and old in runners:
                runners.pop(old)
                former_runners.add(old)
            if action == "COMPROMISED":
                start = fields.get("from_position", item.position)
                start = start if isinstance(start, int) and not isinstance(start, bool) else 0
                compromised[kid] = min(start, compromised.get(kid, start))
        elif key.get("role") == "HUMAN":
            if action in ("REGISTER", "ROTATE") and _human(public) == kid:
                humans[kid] = public
            old = kid if action in ("RETIRE", "COMPROMISED") else gone if action == "ROTATE" else None
            if isinstance(old, str) and old in humans:
                humans.pop(old)
                former.add(old)
            if action == "COMPROMISED":
                start = fields.get("from_position", item.position)
                start = start if isinstance(start, int) and not isinstance(start, bool) else 0
                compromised_humans[kid] = min(start, compromised_humans.get(kid, start))
    return TrustRoots(issue, retired, compromised, humans, frozenset(former), retired_at, runners,
                      frozenset(former_runners), compromised_humans)


def lineage_closure(session: str, inputs: list[str], attestations: Mapping[str, list[str]]) -> list[str]:
    """The attestation closure of a launched session (§12.2; Phase F reading F11): the session, then every session
    reachable through the input sessions of stored launch attestations, sorted, and ``UNKNOWN`` when an input
    session has no stored attestation, so the closure is open and never disjoint from anything."""

    seen, frontier, open_ = {session}, list(inputs), False
    while frontier:
        current = frontier.pop()
        if current in seen:
            continue
        seen.add(current)
        if current in attestations:
            frontier.extend(attestations[current])
        else:
            open_ = True
    return [session, *sorted(seen - {session}), *(["UNKNOWN"] if open_ else [])]


def stored_attestations(objects: Mapping[str, bytes], bindings: set[str]) -> dict[str, list[str]]:
    """Session -> its input sessions, from the launch attestations of the stored binding objects that admitted
    records name (``bindings``: their ``binding.envelope`` digests), each verified when its records were admitted.
    No other stored object is read, so a record cannot inject an attestation (plan review 8a41539 B1). A session
    two bindings attest differently is left out, so its closure stays open."""

    out: dict[str, list[str]] = {}
    conflicted: set[str] = set()
    for digest in sorted(bindings):
        data = objects.get(digest)
        try:
            value = json.loads(data) if data is not None else None
        except ValueError:
            continue
        attestation = value.get("attestation") if isinstance(value, dict) else None
        if isinstance(attestation, dict) and isinstance(attestation.get("session"), str) \
                and isinstance(attestation.get("input_sessions"), list):
            session = attestation["session"]
            inputs = [x for x in attestation["input_sessions"] if isinstance(x, str)]
            if session in out and out[session] != inputs:
                conflicted.add(session)
            out.setdefault(session, inputs)
    return {k: v for k, v in out.items() if k not in conflicted}


__all__ = ["TrustRoots", "lineage_closure", "stored_attestations", "trust_roots"]
