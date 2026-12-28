"""Admission requests (Manual §8.1; catalogue §8.1): the one public surface through which other components submit.

A request is a JSON object built by machinery:

- ``binding``: the task envelope that produced it (§12.2), or ``{"human": ...}`` for records an authenticated human
  records directly (§25.1); ``None`` authenticates nothing (``AUTH_ENVELOPE``);
- ``claims``: the obligation identities whose discharge it claims, possibly none;
- ``base_position`` and ``base_commit``: the admitted position and integration commit it worked from;
- ``candidates``: its candidate commits on isolated refs, empty for a records-only request;
- ``adopted_deltas``: the quarantined structural deltas it adopts;
- ``records``: the records it submits, each carrying its own ``id``;
- ``objects``: the ``LEDGER``-store objects its records reference, by digest, as canonical JSON text.

Its identity is ``sha256("ssds.request.v1" ‖ JCS(request without request_id))`` [D3 decision], so a repeated
identical request is recognised and returns the recorded decision, appending nothing.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from typing import Any

from ssds.core.api.v1 import canonical_json
from ssds.derivation import Finding, Obligation, adverse
from ssds.ledger.append import AppendRefused  # a lost compare-and-swap, re-exported for the composition root
from ssds.ledger.qualification import JSON_DEPTH, too_deep
from ssds.ledger.read import with_id


class AdmissionHalted(RuntimeError):
    """Admission does not append: the observed head is not the expected head (absorption is step 6's). ``surfaced`` is the
    finding and the obligation for each record whose abandoned entries the refused source holds (Phase H HR33)."""

    def __init__(self, why: str, surfaced: tuple[tuple[Finding, Obligation], ...] = ()) -> None:
        super().__init__(why)
        self.surfaced = surfaced


class PublicationWaiting(RuntimeError):
    """The publisher's takeover wait is running (catalogue §22.3; gate-lift plan §4.9, R102): another incarnation's
    publication effect is pending with the integration ref at its base, and the wait from this incarnation's first
    observation of it has not passed. Admission appended nothing and spent no compare-and-swap retry; the caller keeps
    the request and retries it. It is no halt and never a recorded decision."""


class EntryInvalid(RuntimeError):
    """Admission does not append an entry that would not verify; the request is set aside, not requeued."""


class BoundaryRefused(RuntimeError):
    """The composition root's entry policy refused the request before validation (reading F1, F120): nothing is
    appended and it is no Admission decision or reason code."""


def observe_only(home_root: Any, ledger_id: str, trees: Any, product: Any, ancestry: Any, entry_policy: Any,
                 parents: Any = None, retained_trees: Any = None) -> Any:
    """Admission composed observe-only for the composition root (reading F120): no publisher, ``product`` read for
    absorptions, ``ancestry`` the ledger repository's graph, ``retained_trees`` its tree reader (what a recovery
    entry's corruption check reads, §22.1, §22.4), ``entry_policy`` checked before validation. This module is
    Admission's one public surface (fitness F11), so the root composes it here."""

    from .engine import Admission
    from .genesis import AdmissionHome

    return Admission(AdmissionHome(home_root), ledger_id, trees, product=product, ancestry=ancestry,
                     retained_trees=retained_trees, entry_policy=entry_policy, parents=parents)


def recovery_source(path: Any, head: str | None, genesis: str | None = None) -> Any:
    """Another chain of the ledger to continue from, as the operator names it (Phase H HR13), or with no ``path`` the
    replica's own up to ``head`` (HR25); ``genesis`` names the ledger where the home does not (HR31): ``engine.Source``."""

    from .engine import Source

    return Source(path, head, genesis)


def shadow_boundary(request: Any) -> str | None:
    """The real shadow ledger's boundary (reading F1, F120); ``engine.shadow_boundary``, which reads Phase F's
    accepted kinds."""

    from .engine import shadow_boundary as boundary

    return boundary(request)


def fixture_collection_admission(home_root: Any, ledger_id: str, trees: Any, product: Any, ancestry: Any,
                                 parents: Any, retained_trees: Any, ref: str, governed_product: Any) -> Any:
    """Compose the signed fixture's Dispatcher offer writer, with no integration publication capability."""

    from .engine import Admission
    from .genesis import AdmissionHome
    from .publish import CollectionPublisher
    from ssds.ledger.read import L8KN_RULESET, read_chain

    home = AdmissionHome(home_root)
    home.check(ledger_id)
    for directory in (product, governed_product):
        if directory.is_relative_to(home.root.resolve()):
            raise BoundaryRefused("fixture collection repositories must be outside the SSDS home")
    chain = read_chain(home.ledger_repository(ledger_id), ledger_id)
    if chain.genesis is None or chain.genesis["ruleset"]["system"] != L8KN_RULESET:
        raise BoundaryRefused("Dispatcher collection requires a signed /3 shadow fixture")
    publisher = CollectionPublisher(product, ref, governed_product=governed_product)
    publisher.collection_location()
    return Admission(home, ledger_id, trees, product=product, ancestry=ancestry, parents=parents,
                     retained_trees=retained_trees, publisher=publisher, fixture_offers=True,
                     entry_policy=_collection_boundary)


def materialize_collection(publisher: Any, spec: Any, ref: str) -> None:
    """Write the isolated snapshot through Admission's scratch writer."""
    from .publish import PublicationFailed, PublishRefused

    try:
        publisher.materialize(spec, ref)
    except (PublicationFailed, PublishRefused) as exc:
        raise AdmissionHalted(f"cannot materialize the isolated offer: {exc}") from None


def _collection_boundary(request: Any) -> str | None:
    if not isinstance(request, Mapping) or any(request.get(k) != [] for k in ("candidates", "claims", "adopted_deltas")):
        return "Dispatcher collection only submits records-only observations"
    records, binding = request.get("records"), request.get("binding")
    if not isinstance(records, list) or len(records) != 1 or not isinstance(records[0], Mapping) \
            or records[0].get("kind") != "INTAKE_OFFER" or records[0].get("actor_class") != "MACHINERY" \
            or not isinstance(binding, Mapping) or set(binding) != {"dispatcher"}:
        return "Dispatcher collection requires one Dispatcher-signed offer"
    return None


def expected_head(entries: Any, trees: Any = None, ancestry: Any = None) -> str | None:
    """The integration head the last entry left (``Admission.expected_head``), with the composition's tree and graph
    readers: an accepted equivalent publication is decided on them, and without them that question raises (gate-lift
    plan §4.9, R100; L7b's routed finding 4)."""

    from .engine import Admission

    return Admission.expected_head(entries, trees, ancestry)


REQUEST_FIELDS = frozenset({"binding", "claims", "base_position", "base_commit", "candidates", "adopted_deltas",
                            "records", "objects"})
REPORT_KINDS = frozenset({"FINDING", "AMENDMENT_REQUEST", "BLOCKER", "HUMAN_QUESTION"})
#: Observations a designated runner's execution produces (§17.5).
RUNNER_OBSERVATIONS = frozenset({"REALIZATION", "CHECK_EXECUTION"})


def without_request_id(request: Any) -> Any:
    """The request itself: an identity its sender supplies is no part of it (Phase H H7R5)."""

    return {k: v for k, v in request.items() if k != "request_id"} if isinstance(request, Mapping) else request


def request_id(request: Any) -> str:
    """The request's content identity (catalogue §8.1). A request that is not an object, or that canonical JSON
    cannot encode (a float, a non-string key), still gets a deterministic identity, so its rejection is recorded
    once and repeats return it (Manual §25.4: untrusted input is data). So does one nested deeper than any door lets
    in, where canonical JSON would work or fail by the caller's stack (Phase H H7R5)."""

    body = without_request_id(request)
    if too_deep(body, JSON_DEPTH):
        return _deep_identity(body)
    try:
        return "sha256:" + hashlib.sha256(b"ssds.request.v1" + canonical_json(body)).hexdigest()
    except (ValueError, TypeError):
        return "sha256:" + hashlib.sha256(b"ssds.request.v1.unencodable" + repr(body).encode("utf-8")).hexdigest()


def _deep_identity(body: Any) -> str:
    """The identity of a body of any depth, by a walk without recursion: each scalar as its type, length and bytes, each
    list or mapping as its type and count before its members, a mapping's in the order of their encoded keys."""

    def encoded(value: Any) -> bytes:
        data = (value if isinstance(value, str) else repr(value)).encode("utf-8", "surrogatepass")
        return b"%s:%d:%s" % (type(value).__name__.encode("utf-8"), len(data), data)

    digest, stack = hashlib.sha256(b"ssds.request.v1.deep"), [body]
    while stack:
        value = stack.pop()
        if isinstance(value, Mapping):
            digest.update(b"mapping:%d:" % len(value))
            for key in sorted(value, key=encoded, reverse=True):
                stack += (value[key], key)
        elif isinstance(value, (list, tuple)):
            digest.update(b"list:%d:" % len(value))
            stack += reversed(value)
        else:
            digest.update(encoded(value))
    return "sha256:" + digest.hexdigest()


#: The task envelope's fields (catalogue §12.2; the ``retained`` field is dropped, G2 register RR-2), with the
#: rendered brief's content identity, which Manual §16.4 records in the envelope.
ENVELOPE_FIELDS = frozenset({"task_id", "obligation_id", "role", "contract_revision", "governs", "route", "lineage_class",
                             "input_sessions", "issued_at_position", "issue_key_id", "predecessors", "brief"})
ROUTES = frozenset({"HARNESS", "MANUAL", "GIT_ENVELOPE"})
#: The launch attestation's fields (§12.2): the task and the envelope it was launched under, its fresh session, the
#: sessions of its inputs and the per-task credential's public key (Review e6ac009 B3: a closed set).
ATTESTATION_FIELDS = frozenset({"task_id", "envelope", "session", "input_sessions", "credential_key"})


def _digest(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value)).hexdigest()


def binding_object(binding: Mapping[str, Any]) -> dict[str, Any]:
    """What a task binding stores in the ledger, so derivation and replay read it from the ledger alone (§12.2): the
    envelope, its issue-key signature and the launch attestation; never the per-task credential's request
    signature, which is about one request."""

    return {k: binding.get(k) for k in ("envelope", "signature", "attestation", "attestation_signature")}


def binding_digest(binding: Mapping[str, Any]) -> str:
    """The digest a bound record's ``binding.envelope`` names: that of the stored binding object."""

    return _digest(binding_object(binding))


def envelope_digest(envelope: Mapping[str, Any]) -> str:
    """The envelope's own content identity: what its issue-key signature covers and its attestation names."""

    return _digest(dict(envelope))


def envelope_message(envelope: Mapping[str, Any]) -> bytes:
    return b"ssds envelope " + envelope_digest(envelope).encode("ascii") + b"\n"


def attestation_message(attestation: Mapping[str, Any]) -> bytes:
    return b"ssds launch " + _digest(dict(attestation)).encode("ascii") + b"\n"


def request_message(request: Mapping[str, Any]) -> bytes:
    """What a per-task credential or an authenticated human signs: the request's identity without its binding."""

    return b"ssds request " + request_id({**request, "binding": None}).encode("ascii") + b"\n"


def snapshot_secret_detected(base: Any, snapshot: Any) -> bool:
    """Admission's credential check for a proposed collected snapshot."""

    from .checks import secret_detected

    return any(base.get(path) != entry and secret_detected([path, entry.data.decode("utf-8", "replace")])
               for path, entry in snapshot.items())


def resubmitted(body: Mapping[str, Any], refused_id: str, envelope: str) -> dict[str, Any]:
    """The record a re-issue resubmits (catalogue §8.3 step 3; Phase F reading F74): the retained ``body`` unchanged
    but for its binding, which names the re-issued envelope ``envelope``, and its provenance, which cites the refusal
    of ``refused_id``; its identity is recomputed."""

    provenance = body.get("provenance")
    return with_id({**body, "binding": {**body["binding"], "envelope": envelope},
                    "provenance": {**(provenance if isinstance(provenance, Mapping) else {}), "reissue_of": refused_id}})


def never_lost(record: Mapping[str, Any]) -> bool:
    """Reports, challenges, failing assessments, adverse judgments and designated-runner observations: admitted
    whatever the request's fate when they pass their own checks (catalogue §8.3 step 6)."""

    kind, outcome = record.get("kind"), record.get("outcome")
    if not isinstance(kind, str) or not (outcome is None or isinstance(outcome, str)):
        return False  # total over untrusted input: a malformed record is never-lost to no one (Manual §25.4)
    if kind in REPORT_KINDS or kind == "CHALLENGE":
        return True
    if kind == "EVIDENCE_ASSESSMENT" and outcome == "FAIL":
        return True
    if "outcome" in record and adverse({"kind": kind, "outcome": outcome}):  # the derivation owner (§5.10 (a))
        return True
    actor = record.get("actor")
    return kind in RUNNER_OBSERVATIONS and isinstance(actor, str) and actor.startswith("machinery:")


def preparation_problems(request: Any) -> list[str]:
    """The existing bounds/secret/schema checks before retaining a new unsigned showing.

    Admission still performs its own checks on the signed request. This preflight
    supplies no authentication, authorization or gate judgment.
    """
    from .checks import request_problems, record_problems
    from ssds.ledger.read import record_violations

    problems = set(request_problems(request) + [problem for record in request["records"]
                   for problem in record_problems(record, record_violations)])
    return sorted(problems)


def over_object_bound(data: bytes) -> bool:
    """Whether ``data`` is more than one object of a request may be (Manual §25.4)."""

    from .checks import MAX_OBJECT_BYTES

    return len(data) > MAX_OBJECT_BYTES


def retained_object_check(entries: Any, digest: str) -> tuple[bytes | None, str | None]:
    """A retained ``LEDGER`` object's bytes in a named prefix and its §24.1 result (C1 addendum §4.3; SD-285, N3).

    ``entries`` are the authenticated chain entries through the named position, whose object bytes the chain reader
    checked against their digests; an object only a later entry retains is absent here. The result is bound to the
    actual bytes and to the entry path that retained them, by rerunning that path's own check over those bytes:
    an ``ADMISSION`` entry is the request path, whose step 1 applies the §24.1 checks to every request object (the
    intake predicate re-applied); the genesis entry's policy and analyzers objects get SD-286's genesis object scan,
    in the role the signed genesis ruleset gives the digest (§6 (b); ``genesis_object_check``). Either gives
    ``"NO_HIT"`` or ``"HIT"``; a hit on any applicable path is a hit. An object no such path retained (a lifecycle
    or absorption entry's) has no result: ``None``. Nothing is inferred from retention, the ledger's age or the code
    that admitted it; no result is never "checked", and no hit is never confidentiality clearance."""

    from .checks import verified_objects
    from .genesis import genesis_object_check

    held = [entry for entry in entries if digest in entry.objects]
    if not held:
        return None, None
    data = held[0].objects[digest]
    results = set()
    if any(entry.entry.get("entry_kind") == "ADMISSION" for entry in held):
        try:
            good, problems = verified_objects({digest: data.decode("utf-8")})
        except UnicodeDecodeError:
            good, problems = {}, []
        results.add("NO_HIT" if digest in good else "HIT" if "SECRET_DETECTED" in problems else None)
    for entry in held:
        lifecycle = entry.entry.get("lifecycle")
        if entry.entry.get("position") == 0 and isinstance(lifecycle, Mapping) and lifecycle.get("kind") == "GENESIS":
            results.add(genesis_object_check(lifecycle, digest, data))
    return data, ("HIT" if "HIT" in results else "NO_HIT" if "NO_HIT" in results else None)


__all__ = ["ATTESTATION_FIELDS", "AdmissionHalted", "AppendRefused", "BoundaryRefused", "ENVELOPE_FIELDS",
           "EntryInvalid", "REPORT_KINDS", "REQUEST_FIELDS", "ROUTES", "RUNNER_OBSERVATIONS", "attestation_message",
           "binding_digest", "binding_object", "envelope_digest", "envelope_message", "expected_head", "never_lost",
           "observe_only", "over_object_bound", "preparation_problems", "PublicationWaiting", "recovery_source", "request_id", "request_message", "resubmitted",
           "retained_object_check", "shadow_boundary"]
