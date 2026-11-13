"""Human-gated lifecycle records: ``KEY_LIFECYCLE`` (Manual §25.2; catalogue §25.2; Phase F reading F5),
``LINEAGE_RETIREMENT`` (catalogue §24.2; step 7a, readings F44-F45; :func:`retirement_problems`), and step 7g's
field checks (reading F64): :func:`replica_problems`, :func:`migration_problems`, :func:`redaction_problems`.

The human gate signs the record for one place in one ledger: the ledger id, the position the entry will take and
the digest of the head it extends, with the record's identity without the provenance that carries the approval. A
signature is spent by its entry, so an old approval cannot be replayed onto this ledger or another one, and an
already-admitted lifecycle record is refused besides (Review e6ac009 B5).

Each action has a closed key shape (Review e6ac009 B6). Every key object is ``{role, id, public_key}``, and a
rotation adds ``retires``, the in-force key it replaces; ``id`` is the key's own identity (``ed25519:`` of an issue
key's raw public key, the OpenSSH fingerprint of a human's), so no id is ever bound to another key. A
registration or rotation introduces a key never known before; a retirement names a key in force with its public
key; a compromise names a known key, and declaring it again only moves its position earlier, so no admitted
compromise is ever relaxed (re-check a71cca2 N1). Only an issue key's retirement or rotation lists outstanding envelopes, and
only a compromise names a position. A designated runner's key, an external custody runner's custody identity
included, changes through this path with role ``RUNNER`` (step 9a, reading F76); one key serves one role, so a key
known in either Ed25519 role is never registered in the other. Admission host keys are not rotated through this path
yet (the engine's own key switch is a later step): that role is refused.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from typing import Any

from ssds.derivation import TrustRoots, forbidden_repositories
from ssds.ledger.read import human_key_id, is_digest, is_mode, is_token, is_unit, ledger_ref, record_id

from .checks import secret_detected

ACTIONS = frozenset({"REGISTER", "ROTATE", "RETIRE", "COMPROMISED"})
ROLES = frozenset({"ISSUE", "RUNNER", "HUMAN"})
_PUBLIC_HEX = re.compile(r"[0-9a-f]{64}")


def lifecycle_message(ledger_id: str, position: int, prev: str, record: Mapping[str, Any]) -> bytes:
    """What the human gate signs: this ledger, this position after the head ``prev``, and the record."""

    identity = record_id({**record, "provenance": None})
    return f"ssds lifecycle {ledger_id} #{position} {prev} {identity}\n".encode("ascii")


def key_identity(role: Any, public_key: Any) -> str | None:
    """The identity a key of ``role`` with ``public_key`` has, or ``None`` when the key is not well formed."""

    if not isinstance(public_key, str):
        return None
    if role == "HUMAN":
        try:
            return human_key_id(public_key)
        except Exception:  # any malformed line is simply not a key (Manual §25.4)
            return None
    if _PUBLIC_HEX.fullmatch(public_key):
        return "ed25519:" + hashlib.sha256(bytes.fromhex(public_key)).hexdigest()
    return None


def lifecycle_problems(fields: Any, roots: TrustRoots, position: int) -> list[str]:
    """Why a ``KEY_LIFECYCLE`` record's fields cannot be admitted at ``position`` under ``roots``; none if it can."""

    if not isinstance(fields, Mapping) or not isinstance(fields.get("action"), str) or fields["action"] not in ACTIONS \
            or not isinstance(fields.get("key"), Mapping):
        return ["a lifecycle record names an action and a key object"]
    action, key = fields["action"], fields["key"]
    role = key.get("role")
    if not isinstance(role, str) or role not in ROLES:
        return [f"keys of role {role!r} do not change through this path yet"]
    problems = []
    shape = {"role", "id", "public_key"} | ({"retires"} if action == "ROTATE" else set())
    if set(key) != shape:
        problems.append(f"a {action} key object has exactly the fields {sorted(shape)}")
    kid = key.get("id")
    if not isinstance(kid, str) or key_identity(role, key.get("public_key")) != kid:
        return problems + ["the key's id is not its public key's identity"]  # nothing below reads an unhashable id
    allowed = {"action", "key"} | ({"outstanding"} if role == "ISSUE" and action in ("RETIRE", "ROTATE") else set()) \
        | ({"from_position"} if action == "COMPROMISED" else set())
    if set(fields) - allowed:
        problems.append(f"a {role} {action} carries only {sorted(allowed)}")
    runner_keys = set(roots.runners) | set(roots.former_runners)
    issue_keys = set(roots.issue) | set(roots.retired) | (set(roots.compromised) - runner_keys)
    if role == "ISSUE":
        in_force, known = roots.issue, issue_keys
    elif role == "RUNNER":
        in_force, known = roots.runners, runner_keys
    else:
        in_force = roots.humans
        known = set(roots.humans) | set(roots.former_humans)
    fresh = issue_keys | runner_keys if role != "HUMAN" else known  # one Ed25519 key serves one role
    if action in ("REGISTER", "ROTATE") and kid in fresh:
        problems.append(f"{kid} is already known; a new key has a new identity")
    if action == "ROTATE" and (not isinstance(key.get("retires"), str) or key["retires"] not in in_force):
        problems.append("a rotation retires a key in force")
    if action == "RETIRE":
        if in_force.get(kid) != key.get("public_key"):
            problems.append("a retirement names a key in force")
        elif role == "HUMAN" and set(in_force) == {kid}:
            problems.append("the last human key is never retired: rotate it")
    if action == "COMPROMISED":
        if kid not in known:
            problems.append("a compromise names a known key")
        start = fields.get("from_position", position)
        if not isinstance(start, int) or isinstance(start, bool) or not 0 <= start <= position:
            problems.append("a compromise's position is one the ledger has reached")
        elif role in ("ISSUE", "RUNNER") and kid in roots.compromised and start >= roots.compromised[kid]:
            problems.append("a key is never un-compromised: a new declaration only moves its position earlier")
    return problems


def retirement_problems(fields: Any, ledger_id: str) -> list[str]:
    """Why a ``LINEAGE_RETIREMENT`` record's fields cannot be admitted to ``ledger_id``; none if they can.

    Its successor is named for discovery only (reading F44, Q-F13): ``{ledger_id, genesis_digest}``, another
    ledger, with no binding and no claim of equal state, so nothing else is carried.
    """

    if not isinstance(fields, Mapping) or set(fields) != {"successor"} or not isinstance(fields["successor"], Mapping):
        return ["a retirement carries exactly its successor"]
    successor = fields["successor"]
    problems = []
    if set(successor) != {"ledger_id", "genesis_digest"}:
        problems.append("a successor is exactly {ledger_id, genesis_digest}")
    if not is_unit(successor.get("ledger_id")):
        problems.append("a successor's ledger_id is a ledger id")
    elif successor["ledger_id"] == ledger_id:
        problems.append("a ledger is never its own successor")
    if not is_digest(successor.get("genesis_digest")):
        problems.append("a successor's genesis_digest is a digest")
    return problems


def replica_problems(fields: Any, ledger_id: str, current: Any) -> list[str]:
    """A ``REPLICA_REDESIGNATION``'s fields (step 7g, reading F64): exactly a ``location`` of genesis's shape,
    ``{repository, ref}``, on this ledger's ref, naming a repository other than the one in force. The gate refuses
    the kind until Phase H's replica restore (SD-75)."""

    if not isinstance(fields, Mapping) or set(fields) != {"location"} or not isinstance(fields["location"], Mapping):
        return ["a replica redesignation carries exactly its location"]
    location = fields["location"]
    problems = []
    if set(location) != {"repository", "ref"}:
        problems.append("a location is exactly {repository, ref}")
    if location.get("ref") != ledger_ref(ledger_id):
        problems.append("a location names this ledger's ref")
    if not is_token(location.get("repository")):
        problems.append("a location's repository is a token")
    elif isinstance(current, Mapping) and location["repository"] == current.get("repository"):
        problems.append("the replica named is the one in force")
    return problems


def migration_problems(fields: Any, ledger_id: str) -> list[str]:
    """A ``LINEAGE_MIGRATION``'s fields (step 7g, reading F64): exactly a ``predecessor`` ``{ledger_id,
    last_position, last_entry_digest}`` naming another ledger. It is refused until Q-F16 places §24.2's
    equal-state qualification, the replacement lineage's re-encoding."""

    problems = ["a lineage migration needs §24.2's equal-state qualification, which Q-F16 places"]
    if not isinstance(fields, Mapping) or set(fields) != {"predecessor"} or not isinstance(fields["predecessor"], Mapping):
        return problems + ["a lineage migration carries exactly its predecessor"]
    predecessor = fields["predecessor"]
    if set(predecessor) != {"ledger_id", "last_position", "last_entry_digest"}:
        problems.append("a predecessor is exactly {ledger_id, last_position, last_entry_digest}")
    if not is_unit(predecessor.get("ledger_id")) or predecessor.get("ledger_id") == ledger_id:
        problems.append("a predecessor is another ledger")
    position = predecessor.get("last_position")
    if not isinstance(position, int) or isinstance(position, bool) or position < 0:
        problems.append("a predecessor's last_position is a position")
    if not is_digest(predecessor.get("last_entry_digest")):
        problems.append("a predecessor's last_entry_digest is a digest")
    return problems


def redaction_problems(fields: Any, stored: Any) -> list[str]:
    """A ``REDACTION_NOTICE``'s fields (step 7g, reading F64; §24.2's rotation branch): exactly ``objects``, a
    non-empty list of distinct digests the ledger stores. The notice is recorded; nothing is derived from it."""

    if not isinstance(fields, Mapping) or set(fields) != {"objects"} or not isinstance(fields["objects"], list):
        return ["a redaction notice carries exactly its objects"]
    objects = fields["objects"]
    problems = []
    if not objects or len(set(objects)) != len(objects):
        problems.append("a redaction notice names distinct objects, at least one")
    if any(d not in stored for d in objects):
        problems.append("a redaction notice names only objects the ledger stores")
    return problems


__all__ = ["ACTIONS", "IDENTITY_KINDS", "ROLES", "identity_problems", "key_identity", "lifecycle_message",
           "lifecycle_problems", "migration_problems", "mode_transition_problems", "redaction_problems",
           "replica_problems", "retirement_problems"]


#: Kinds whose subject's mode a ``MODE_TRANSITION`` never changes here (Phase G plan GR29): the reserved leaves, which
#: carry no authority, and an external unit, accepted only through its pin and consultation (§20.1-§20.2).
_UNMOVED_KINDS = frozenset({"UNCLASSIFIED", "MANIFEST", "POLICY", "EXTERNAL"})


def mode_transition_problems(fields: Any, state: Any) -> list[str]:
    """A non-cutover ``MODE_TRANSITION`` at the held head (Manual §19.1; Phase G plan GR29): an effective subject of a
    kind that may move, whose current mode is one of GR28's forms and differs from the new one, neither side
    ``NATIVE`` (a cutover or a rollback, step 7) nor ``UNCLASSIFIED``.

    The unit form ``{unit, from, to}`` (gate-lift plan R157) is refused here, schema-valid or not, until its carrier
    path exists: a unit transition travels in its carrier's frame and acts at integration (A11:164, Manual §19.1),
    and history replays only ``subject`` and ``mode``. L8k lifts this for non-NATIVE transitions, L9 for NATIVE."""

    if isinstance(fields, Mapping) and "unit" in fields:
        return ["a unit MODE_TRANSITION is not admitted until its carrier path exists (L8k; NATIVE at L9)"]
    if not isinstance(fields, Mapping) or not isinstance(fields.get("mode"), Mapping):
        return []  # the record's own grammar reports it
    subject, mode = fields.get("subject"), dict(fields["mode"])
    if not isinstance(subject, str):
        return []  # the record's own grammar reports it
    structure = state.view.structure
    if subject not in structure.units or structure.subj(subject) != subject:
        return [f"{subject!r} is not an effective subject at the held head (a part has no mode)"]
    if structure.kind(subject) in _UNMOVED_KINDS:
        return [f"a {structure.kind(subject)} subject's mode is not changed by a MODE_TRANSITION"]
    current = dict(state.h.mode(state.n, subject))
    problems = []
    if not is_mode(current):
        problems.append(f"{subject}'s current mode {current} is outside the closed mode forms")
    if current == mode:
        problems.append(f"{subject} is already in that mode")
    if "NATIVE" in (current.get("mode"), mode.get("mode")):
        problems.append("a transition to or from NATIVE is a cutover or a rollback (step 7)")
    if "UNCLASSIFIED" in (current.get("mode"), mode.get("mode")):
        problems.append("UNCLASSIFIED has no derived meaning for a subject yet")
    return problems


#: S-6's identity kinds (gate-lift plan R167): observing head kinds in the engine's ``OPT_IN_LIFECYCLE``, opted in per
#: fixture composition as the 6b subject form is, each checked by :func:`identity_problems`.
IDENTITY_KINDS = frozenset({"REPOSITORY_IDENTITY", "PROJECT_FORK"})


def identity_problems(kind: str, fields: Any, lists: list, position: int, policy: Any, actor: Any) -> list[str]:
    """Why a ``REPOSITORY_IDENTITY`` or ``PROJECT_FORK`` at ``position`` cannot be admitted (gate-lift plan R167; A11
    §4.7, Manual §19.9 as amended); none if it can. The caller has already checked that ``actor`` is a human under the
    trust roots in force on this ledger's own chain, with a verifying approval (§3.5; on a fork, PC-B6).

    - **Who may declare.** ``policy`` is the policy in force at the held head (``policy_at``). Its ``[identity]
      designated``, when set, gates both kinds (R171's T-G2): the actor must be listed. Unset, A11's default holds:
      any rooted human. A policy the parser refuses (``None``) refuses both kinds, the safe side.
    - **Secret scan.** The locators are scanned as genesis's are (R10, SD-146).
    - **Fork disjointness.** The new list shares no locator with any list declared before the latest
      ``PROJECT_FORK`` at or before ``position``, the new record included when it is the fork (the A11 model's
      ``forbidden``). ``lists`` is ``repository_lists`` at the held head. Checked here only; derivation does not
      re-check at read."""

    problems = []
    if policy is None:
        problems.append("the policy in force does not parse, so who designates repository identities is unknown "
                        "(refused, the safe side)")
    elif policy.identity_designated is not None and actor not in policy.identity_designated:
        problems.append(f"{actor} is not among the humans [identity] designated names for a {kind}")
    repositories = fields.get("repositories") if isinstance(fields, Mapping) else None
    if not isinstance(repositories, list) or not all(isinstance(x, str) for x in repositories):
        return problems  # the record's own grammar reports it
    if secret_detected(repositories):
        problems.append("SECRET_DETECTED in a repository locator")
    shared = set(repositories) & forbidden_repositories([*lists, (position, kind, tuple(repositories))], position)
    if shared:
        problems.append(f"the list shares {sorted(shared)} with a list declared before the latest PROJECT_FORK "
                        f"(A11 §19.9: a fork answers for none of its source's repositories)")
    return problems
