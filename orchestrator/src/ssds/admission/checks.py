"""Validation steps 1 and 2 (Manual §8.3; catalogue §8.3, §8.4, §24.1, §25.4): schema, secrets and bounds; reference.

Each check returns reason codes from the closed list of schema version 1 (catalogue §8.4: the members of each ``*``
family are delegated and closed per schema version). Request-level reasons reject the request; record-level
reasons refuse a record, and a never-lost record that passes its own checks is still admitted (step 6). Every
record is checked on its own, whatever the request's other faults, so salvage never admits an unchecked record.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping
from typing import Any
from types import MappingProxyType

from ssds.core.api.v1 import canonical_json
from ssds.ledger.qualification import MAX_DEPTH, RECOVERY_RECORDS, too_deep
from ssds.ledger.read import (CONTROL_RE, KINDS, TARGET_TYPES, human_key_id, is_commit, is_digest, is_token, record_id,
                              submits)

from .request import REQUEST_FIELDS, binding_digest, binding_object

#: The closed reason codes of schema version 1, by step (catalogue §8.4). The ``*`` families' members are fixed
#: here; a needed refusal with no code returns to Stage S (Phase F reading F6).
REASONS = frozenset({
    # step 1
    "SCHEMA_REQUEST", "SCHEMA_RECORD", "SCHEMA_BOUND", "SCHEMA_OBJECT", "SCHEMA_UNSUPPORTED", "SECRET_DETECTED",
    # step 2
    "REF_BASE", "REF_RECORD", "REF_REVISION", "REF_OBJECT", "REF_OBLIGATION", "REF_DUPLICATE",
    "REF_PRODUCING_CONTEXT", "REF_TRANSFORMATION", "REF_DELTA", "REF_ADOPTION", "REF_TARGET", "REF_EXECUTION",
    "REF_INTAKE", "REF_OUTCOME", "REF_REVIEW",  # L8l offer custody, disposition and review
    "REF_REBASE_IDENTITY",  # L4b: a candidate that is another submitted transformation's merge-branch rebase (I5)
    # gate-lift L8f (C36, SD-187; R162): a foreign change's disposition, a QUARANTINE path it did not change or add and
    # a basis without its target; Stage S notes for the L10 round (BASIS_MINIMUM at step 2 is a reading: catalogue
    # §10's minimum basis is a step-6 notion)
    "REF_PATHS", "BASIS_MINIMUM",
    # step 3: authentication and authorization (Phase F steps 3-4)
    "AUTH_ENVELOPE", "AUTH_ACTOR", "AUTH_VERSION", "AUTH_ROLE_KIND", "AUTH_TARGET_PART", "AUTH_TARGET_REVOKED",
    "AUTH_ILL_FORMED", "AUTH_TARGET_NOT_CURRENT", "AUTH_TARGET_NOT_EFFECTIVE", "AUTH_SUPERSEDES",
    "AUTH_WRITE_SCOPE", "AUTH_PROTECTED", "READING_CONTRADICTION",
    # step 4, structure (Phase F step 4c): STRUCT_<code> for each §1.9 static check and STRUCT_TERM_UNRESOLVED,
    # STRUCT_RESERVED_LEAF, STRUCT_MODE_MIXED, STRUCT_REVALIDATE, STRUCT_SDG_*, STRUCT_ILLEGAL_CYCLE,
    # STRUCT_SINGLE_DEFINER and STRUCT_MANIFEST_UNPARSED (reading F15); RELATION_<code> for each S0 relation defect
    "STRUCT_MERGE_CONFLICT", "FREEZE_SOURCE", "FREEZE_DESTINATION", "ENACTMENT_MISSING", "ENACTMENT_CUTOVER", "ENACTMENT_RELEASE",
    "ENACTMENT_ROLLBACK",  # 7b-iii-R7: a rollback-specific permission failure, never on its merits
    # step 5's checks other than cycles (SD-68), realized by Phase F step 4d
    "DEP_TARGET_ORDER", "DEP_TARGET_KIND", "DEP_COUNTER_CHALLENGE", "DEP_OWN_SUBJECT", "DEP_CONSUMER",
    "CYCLE_SUPPORT", "CYCLE_WARRANT", "STALE_BASIS",  # CYCLE_WARRANT is not emitted until Stage S defines it (reading F25)
    # step 6: SD-244, register revision 11 row 3; passing work REVIEW only, never a merit refusal
    "REVIEW_BASIS_MINIMUM",
    # step 7, legality (Phase F step 5; the delegated OBLIGATION_* members named by reading F34, Stage S notes)
    "OBLIGATION_NOT_DERIVED", "OBLIGATION_RESULT_DUPLICATE", "OBLIGATION_DISCHARGED", "OBLIGATION_CONTRACT_STALE",
    "OBLIGATION_PREDICATE_UNMET", "OBLIGATION_CLAIM_UNSUPPORTED", "OBLIGATION_REENACTED", "OBLIGATION_ANSWERED",
    "OBLIGATION_REVIEW_OPEN", "OBLIGATION_PARTITION_INVALID", "STALE_RETAINED", "CONFORMANCE_RESULT",
    "OBLIGATION_PLAN_CHANGE_MISSING",  # gate-lift C8 (SD-156): a new member, a Stage S note for the L10 round
    "OBLIGATION_RESULT_MISSING", "OBLIGATION_TASK_ENDED",  # gate-lift C11 (SD-159): R9, Stage S notes for L10
    "OBLIGATION_EVIDENCE_UNRERUN",  # gate-lift L5e (SD-167, C21): step 8's wait for affected reruns, non-merit
    "OBLIGATION_OUTCOME_INVALID",  # gate-lift R140 (A16): DECLINE on an item decision not a kept fence's (F34; L10)
    "CONFORMANCE_FAILED", "CONFORMANCE_INCOMPLETE", "NOT_SETTLED",
    # step 8 and step 9
    "REGRESSION", "HEAD_MOVED",
})

# S-43 R43-6 / SD-284: frozen, finite schema-2 additions. Membership
# never enables an operation. SCHEMA_POLICY has no emitting owner in slice 2a.
SCHEMA2_GATE_REASONS = frozenset({
    "REF_GATE_SHOWING", "OBLIGATION_GATE_EVIDENCE", "OBLIGATION_GATE_MISSING_RECORDS",
    "OBLIGATION_GATE_COVERAGE", "SCHEMA_POLICY",
})
REASONS_BY_SCHEMA = MappingProxyType({1: REASONS, 2: REASONS | SCHEMA2_GATE_REASONS})


def reasons_for_schema(schema: int) -> frozenset[str]:
    """Closed vocabulary at the record's version; never infer a future schema."""
    if type(schema) is not int or schema not in REASONS_BY_SCHEMA:
        raise ValueError("unsupported reason-code schema")
    return REASONS_BY_SCHEMA[schema]


#: The codes that refuse an integration on its candidate's merits (reading F35): a rejection carrying only these
#: names ``X``, so the item takes a new iteration (``Items.refused``). A rejection for anything else leaves the
#: candidate pending: a binding, an unbuilt check, a moved head, a freeze (the head's state, lifted when its challenge
#: is resolved) or a missing enactment acceptance (the review route's, recorded in ``X``'s frame; review 87b4fa8 B1).
MERIT_PREFIXES = ("STRUCT_", "RELATION_")
MERIT_CODES = frozenset({"AUTH_WRITE_SCOPE", "AUTH_PROTECTED", "CYCLE_SUPPORT", "CYCLE_WARRANT", "STALE_RETAINED",
                         "OBLIGATION_REENACTED", "REGRESSION", "CONFORMANCE_FAILED", "REF_REVIEW"})  # INCOMPLETE waits (step 5d)


def on_merits(reasons: Iterable[str]) -> bool:
    """Whether a rejection's reasons all judge the candidate itself (reading F35)."""

    reasons = set(reasons)
    return bool(reasons) and all(r in MERIT_CODES or r.startswith(MERIT_PREFIXES) for r in reasons)

#: Input bounds at the Admission boundary (Manual §25.4; the values are delegated, proposed defaults).
MAX_RECORDS = 256
MAX_STRING = 4096
MAX_OBJECT_BYTES = 1 << 20
MAX_REQUEST_BYTES = 8 << 20

#: Known credential forms (§24.1 item 2): provider token formats, private-key headers, connection strings. Policy may
#: extend this list and never shrink it.
CREDENTIAL_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"\bASIA[0-9A-Z]{16}\b"),  # AWS, the key id of temporary credentials
    # GitLab; its longer tokens go on after a full stop. The look ahead is bounded, or a long run costs its square
    re.compile(r"\bglpat-(?=[A-Za-z0-9_-]{0,63}[0-9])[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bnpm_[A-Za-z0-9]{36}\b"),
    re.compile(r"\bhf_[A-Za-z]{34}\b"),  # Hugging Face
    re.compile(r"\bpypi-Ag[A-Za-z0-9_-]{50,}"),
    re.compile(r"\b[sr]k_live_(?=[A-Za-z0-9]*[0-9])[A-Za-z0-9]{24,}\b"),  # Stripe
    re.compile(r"\bxapp-[0-9]-[A-Z0-9]+-[0-9]+-[a-f0-9]{32,}\b"),  # Slack, an app's token and a webhook
    re.compile(r"\bhooks\.slack\.com/services/T[A-Z0-9]{6,}/B[A-Z0-9]{6,}/(?=[A-Za-z0-9]*[a-z])[A-Za-z0-9]{20,}\b"),
    re.compile(r"-----BEGIN PGP PRIVATE KEY[ ]BLOCK-----"),
    # addresses the last form does not find: a password without a user, and a scheme in capitals; no placeholder is one
    re.compile(r"\b[A-Za-z][A-Za-z0-9+.-]{0,31}://:(?![$<{%])[^\s@/]+@[^\s/]+"),
    re.compile(r"\b[A-Z][A-Z0-9+.-]{0,31}://[^\s:/@]+:(?![$<{%])[^\s@/]+@[^\s/]+"),
    # each run of scheme characters is looked at once, so the time does not grow with its square (F-H7-9)
    re.compile(r"(?<![a-z0-9+.-])(?=[a-z0-9+.-]*?\b[a-z])[a-z0-9+.-]*://[^\s:/@]+:[^\s@/]+@[^\s/]+"),
)
#: §24.1 [proposed default]: Shannon entropy of at least 4.5 bits per character over any token of at least 20
#: characters. A token of n characters cannot exceed log2(n) bits per character, so the threshold detects little
#: below about 30 characters; recalibrating it is policy's (the step 2 review's note).
ENTROPY_BITS = 4.5
_TOKEN = re.compile(r"[A-Za-z0-9+/=_.-]{20,}")
#: The digest and identity grammars the entropy check exempts (§24.1 "outside fields whose grammar is a digest or
#: identity"): by the value's grammar, never by the key it sits under.
_EXEMPT = (re.compile(r"sha256:[0-9a-f]{64}"), re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}"))
#: Whole values whose grammar is an identity or a signature, never a secret: a human actor's key fingerprint
#: (§25.1), a key id, and an armoured SSH signature (the human authentication of §25.1).
_IDENTITY_VALUES = (
    re.compile(r"human:SHA256:[A-Za-z0-9+/]{43}"),
    re.compile(r"ed25519:[0-9a-f]{64}"),
    re.compile(r"-----BEGIN SSH SIGNATURE-----\n[A-Za-z0-9+/=\n]+-----END SSH SIGNATURE-----\n?"),
)


def _strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, Mapping):
        for k, v in value.items():
            yield from _strings(k)
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def _entropy(token: str) -> float:
    counts = Counter(token)
    return -sum(c / len(token) * math.log2(c / len(token)) for c in counts.values())


def secret_detected(value: Any) -> bool:
    """A known credential form anywhere, or a high-entropy token whose grammar is not a digest or identity."""

    for text in _strings(value):
        if any(p.search(text) for p in CREDENTIAL_PATTERNS):
            return True
        if any(p.fullmatch(text) for p in _IDENTITY_VALUES):
            continue
        for token in _TOKEN.findall(text):
            if any(p.fullmatch(token) for p in _EXEMPT):
                continue
            if _entropy(token) >= ENTROPY_BITS:
                return True
    return False


def oversize(value: Any) -> bool:
    return any(len(text) > MAX_STRING for text in _strings(value))


def content_identity(record: Any) -> str:
    """A refused record's identity: its content digest, never its claimed ``id`` (catalogue §8.3 step 6: refused "by
    identity and reason"), so a refusal is always recordable."""

    try:
        if isinstance(record, Mapping):
            return record_id(record)
        return "sha256:" + hashlib.sha256(b"ssds.element.v1" + canonical_json(record)).hexdigest()
    except (ValueError, TypeError):
        return "sha256:" + hashlib.sha256(b"ssds.element.unencodable" + repr(record).encode("utf-8")).hexdigest()


def verified_objects(objects: Any) -> tuple[dict[str, bytes], list[str]]:
    """The request's ``LEDGER``-store objects that are what their key says (a digest of their canonical JSON text),
    and the step 1 reasons for those that are not."""

    good: dict[str, bytes] = {}
    problems: list[str] = []
    if not isinstance(objects, Mapping):
        return good, ["SCHEMA_REQUEST"]
    for digest, text in objects.items():
        if not is_digest(digest) or not isinstance(text, str) \
                or len(text.encode("utf-8", "surrogatepass")) > MAX_OBJECT_BYTES:
            problems.append("SCHEMA_OBJECT")
            continue
        try:
            data = text.encode("utf-8")
            parsed = json.loads(text)
            if too_deep(parsed):
                raise RecursionError  # as a text that the parser's own stack cannot hold
            canonical = canonical_json(parsed) == data
        except RecursionError:
            problems.append("SCHEMA_BOUND")
            continue
        except (ValueError, TypeError):
            canonical = False
        if not canonical or "sha256:" + hashlib.sha256(data).hexdigest() != digest:
            problems.append("SCHEMA_OBJECT")
            continue
        if secret_detected(parsed):
            problems.append("SECRET_DETECTED")
            continue
        good[digest] = data
    return good, problems


def measured_size(value: Any, limit: int = MAX_REQUEST_BYTES) -> int:
    """An upper estimate of a value's serialized size, measured without encoding it (so an unencodable value
    cannot slip past the byte bound) and without recursion; it stops counting once past ``limit``."""

    total, stack = 0, [value]
    while stack and total <= limit:
        item = stack.pop()
        if isinstance(item, str):
            total += len(item.encode("utf-8", "surrogatepass")) + 2
        elif isinstance(item, Mapping):
            total += 2
            for k, v in item.items():
                stack.append(k)
                stack.append(v)
        elif isinstance(item, (list, tuple)):
            total += 2 + len(item)
            stack.extend(item)
        else:
            total += len(repr(item))
    return total


def over_bounds(request: Any) -> bool:
    """A request beyond a count, depth or byte bound gets no per-record work and salvages nothing (§25.4)."""

    if too_deep(request):
        return True
    if isinstance(request, Mapping):
        records = request.get("records")
        if isinstance(records, list) and len(records) > MAX_RECORDS:
            return True
    return measured_size(request) > MAX_REQUEST_BYTES


def request_problems(request: Any) -> list[str]:
    """Step 1 at the request level: its shape, the grammar of each field, bounds, objects and secrets."""

    if too_deep(request):
        return ["SCHEMA_BOUND"]
    if not isinstance(request, Mapping) or set(request) - {"request_id"} != REQUEST_FIELDS:
        return ["SCHEMA_REQUEST"]
    position = request["base_position"]
    if not isinstance(request["records"], list) or not isinstance(request["claims"], list) \
            or not all(is_token(c) for c in request["claims"]) \
            or not isinstance(request["candidates"], list) or not all(is_commit(c) for c in request["candidates"]) \
            or not isinstance(request["adopted_deltas"], list) \
            or not all(isinstance(d, Mapping) for d in request["adopted_deltas"]) \
            or not isinstance(position, int) or isinstance(position, bool) or not is_commit(request["base_commit"]) \
            or not (request["binding"] is None or isinstance(request["binding"], Mapping)):
        return ["SCHEMA_REQUEST"]
    problems = []
    if over_bounds(request):
        problems.append("SCHEMA_BOUND")
    try:
        canonical_json(dict(request))
    except (ValueError, TypeError):
        problems.append("SCHEMA_REQUEST")
    problems += verified_objects(request["objects"])[1]
    if secret_detected({k: request[k] for k in ("binding", "claims", "adopted_deltas")}):
        problems.append("SECRET_DETECTED")
    return sorted(set(problems))


def guarded_member(record: Any, *, offers: bool = False) -> bool:
    """L8e's member guards (gate-lift plan §4.10, revisions 140 and 144): a new member on a shape Admission already
    accepts, which ``_ACCEPTED`` and ``_shape`` cannot see, refused on every entry path before append until its
    consumer lifts it: per record ``SCHEMA_UNSUPPORTED`` at a request's step 2, and ``EntryInvalid`` or
    ``GenesisRefused`` for the one record a lifecycle or genesis entry carries. Per record, not beside ``gated``: a
    request-level refusal leaves the record passing, and a rejected request salvages a never-lost carrier (a
    ``FINDING``, a human's ``REVIEW NO_PASS``), which F1 passes by kind. Each guard and its consumer:

    - ``TASK_RESULT.offers`` (R152) and ``REVIEW.offer_acceptance`` (R154): L8l;
    - ``EXTERNAL_CONSULTATION.newer`` (R159) was lifted with L8h's real producer and advisory consumer (R175-R177).
      ``repository`` and the three reason tokens were lifted together at L8g (R170); Admission still checks the
      exact repository against the local pin (``REF_TARGET``);
    - an ``{absorption}`` entry in an ``identity`` basis (R160), on any kind, a lifecycle kind's included. L8f (R164)
      lifts it for a foreign disposition only: an ``INTAKE_DISPOSITION`` whose own target is ``{absorption}``, for
      every ``{absorption}`` entry of its basis (its minimum, and any other, which step 2 checks for existence). It
      stays on every other carrier, a delta disposition included, on every entry path (step 2, ``admit_lifecycle``
      and genesis, where no record is an ``INTAKE_DISPOSITION``): a standing refusal, since F1 passes those carriers
      and nothing consumes the member there."""

    if not isinstance(record, Mapping):
        return False  # its own grammar refuses it
    kind = record.get("kind")
    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    if not offers and (kind == "TASK_RESULT" and "offers" in fields
                       or kind == "REVIEW" and "offer_acceptance" in fields):
        return True  # L8l
    if kind == "INTAKE_DISPOSITION" and TARGET_TYPES["absorption"](record.get("target")):
        return False  # L8f (R164): a foreign disposition's basis is read by its own step-2 branch (R162)
    basis = record.get("basis") if isinstance(record.get("basis"), list) else []
    return any(isinstance(e, Mapping) and e.get("mode") == "identity" and TARGET_TYPES["absorption"](e.get("target"))
               for e in basis)  # R160, kept on every other carrier (L8f)


def record_problems(record: Any, schema_violations) -> list[str]:
    """Step 1 at the record level: the closed schema, bounds and the secret scan, each reported."""

    if not isinstance(record, Mapping):
        return ["SCHEMA_RECORD"]
    problems = ["SCHEMA_RECORD"] if schema_violations(record) else []
    if oversize(record):
        problems.append("SCHEMA_BOUND")
    if secret_detected(record):
        problems.append("SECRET_DETECTED")
    return problems


# -- the records of the ledger itself: lifecycle, recovery and genesis (Phase H H7R4, H7R6) -------------------------------

#: The member names that a refusal may print: the schema's, and those of the objects it leaves open. Any other member is
#: named by its position, for its name may be the secret. What is judged does not depend on this list.
_NAMES = frozenset(name for spec in KINDS.values() for name in spec.fields) | frozenset("""
    id kind schema ruleset actor actor_class frame target basis outcome reason supersedes binding governs refs recorded_at
    fields system policy analyzers mode protocol key role public_key retires class N q_a r f location repository ref
    trust_roots admission_keys dispatcher_keys runner_keys human_keys human_mechanism witnesses controls successor
    predecessor ledger_id genesis_digest last_position last_entry_digest units governed ignore scope path prefix file heading
    symbol anchor head lost incident entry position digest exposed opening replaces record account document
    """.split())
_LOST_SET, _KEY_LINE = ("fields", "controls", "witnesses"), ("fields", "key", "public_key")
_Place = tuple[str | int, ...]


def _texts(value: Any) -> Iterator[tuple[_Place, str | None]]:
    """Every text of ``value`` with its place, the names of unknown members included; None for what is nested deeper than
    the bound. Without recursion, so no input can exhaust the stack."""

    stack: list[tuple[_Place, Any]] = [((), value)]
    while stack:
        at, item = stack.pop()
        if isinstance(item, str):
            yield at, item
        elif isinstance(item, (Mapping, list, tuple)) and len(at) >= MAX_DEPTH:
            yield at, None
        elif isinstance(item, Mapping):
            for i, (name, child) in reversed(list(enumerate(item.items(), 1))):
                step = name if name in _NAMES else f"<member {i}>"
                stack.append(((*at, step), child))
                if name not in _NAMES:
                    stack.append(((*at, f"<the name of member {i}>"), name))
        elif isinstance(item, (list, tuple)):
            stack.extend(((*at, i), child) for i, child in reversed(list(enumerate(item))))


def _unscanned_key(at: _Place, text: str, human: bool) -> str:
    """``text``, or of a human's public key line that parses only the comment: the rest is an identity (§24.1)."""

    if not at or at[-1] != "public_key" or not (human and at == _KEY_LINE or "human_keys" in at):
        return text
    try:
        human_key_id(text)
    except Exception:  # any malformed line is simply not a key (Manual §25.4)
        return text
    return "".join(text.split(None, 2)[2:])


def _faults(value: Any, own: Any, shown: Callable[[_Place], bool], human: bool) -> Iterator[tuple[_Place, str, str]]:
    """Each text of ``value`` that no record of the ledger may hold: its place, the reason and what is wrong, by reason: the
    bounds, then control characters where a person is ``shown`` the text, then secrets. ``own`` is ``value`` without what
    may look random."""

    texts, owned = list(_texts(value)), list(_texts(own))
    for at, text in texts:
        if text is None:
            yield at, "SCHEMA_BOUND", f"it is nested deeper than {MAX_DEPTH} levels"
        elif len(text) > MAX_STRING:
            yield at, "SCHEMA_BOUND", f"it is longer than {MAX_STRING} characters"
    for at, text in texts:
        if text is not None and shown(at) and CONTROL_RE.search(text):
            yield at, "CONTROL_CHARACTER", "a person would not see it as it is"
    for at, text in texts:
        if text is not None and any(p.search(_unscanned_key(at, text, human)) for p in CREDENTIAL_PATTERNS):
            yield at, "SECRET_DETECTED", "it looks like a password or a token, and the ledger never forgets one"
    for at, text in owned:
        if text is not None and secret_detected(_unscanned_key(at, text, human)):
            yield at, "SECRET_DETECTED", "it looks like a password or a token, and the ledger never forgets one"


def _refusal(at: _Place, reason: str, wrong: str, genesis: bool = False) -> str:
    """The refusal of one text: the reason, the field and what to change, never the value. Nobody writes the witness
    location of a ``genesis``: it is a folder of the SSDS home."""

    steps = "".join(f"[{step}]" if isinstance(step, int) else f".{step}" for step in at[:8]).lstrip(".")
    if at and at[-1] == "public_key":
        change = "Remove the comment after the key."
    elif genesis and at[:2] == ("fields", "witnesses") and at[-1] == "location":
        change = ("This place comes from `SSDS_HOME`: set `SSDS_HOME` to a shorter or plainer path, and prepare the genesis "
                  "again there.")
    elif reason == "SECRET_DETECTED" and "witnesses" in at and at[-1] == "location":
        change = ("Name this location without a password or a long random part; where that is the path of a mounted disk, "
                  "mount it under a shorter name.")
    else:
        change = {"SCHEMA_BOUND": "Make it shorter.", "CONTROL_CHARACTER": "Write it without line breaks and other control "
                  "characters.", "SECRET_DETECTED": "Write it without that."}[reason]
    return f"{reason} in {steps or 'the record'}{' and below' if len(at) > 8 else ''}: {wrong}. {change}"


def _judged(record: Any) -> Any:
    """``record`` with None in place of what is not judged: the provenance, which Admission writes, and of a recovery
    record all that the gate computes again and compares, so that a person supplies of its fields only the witness set."""

    if not isinstance(record, Mapping):
        return record
    kind, fields, out = record.get("kind"), record.get("fields"), {**record, "provenance": None}
    if not isinstance(kind, str) or kind not in RECOVERY_RECORDS:
        return out
    out["refs"] = None
    if isinstance(fields, Mapping):  # a member that is none of the kind's is not computed: its name may be anything
        out["fields"] = {name: None if name in KINDS[kind].fields else value for name, value in fields.items()}
        if kind == "WITNESS_SET_REDESIGNATION":
            out["fields"]["witnesses"] = fields.get("witnesses")
        elif kind == "LEDGER_LOSS" and isinstance(fields.get("controls"), Mapping):
            out["fields"]["controls"] = {"witnesses": fields["controls"].get("witnesses")}
    return out


def lifecycle_refusal(record: Any, in_force: Callable[[_Place], bool], named: bool | None = None) -> str | None:
    """Why a lifecycle or recovery ``record``, or what a person gave for one, may not enter the ledger for a text it holds
    (Manual §24.1, §25.4; Phase H H7R4, H7R6); None if it may.

    A record repeats what genesis says governs the ledger, a loss may keep the witness set in force, and the retirement of
    a human key repeats its line, whatever they hold: ``in_force`` says whether the record's part is that one, and is asked
    only for a part that a fault lies in. ``named`` says, at a preparation, whether the person named the loss's witness
    set."""

    judged = _judged(record)
    fields = judged["fields"] if isinstance(judged, Mapping) and isinstance(judged.get("fields"), Mapping) else {}
    kind, key = judged.get("kind") if fields else None, fields.get("key")
    human = kind == "KEY_LIFECYCLE" and isinstance(key, Mapping) and key.get("role") == "HUMAN"
    repeats = [("governs",)] + ([_LOST_SET] if kind == "LEDGER_LOSS" else [_KEY_LINE] if human
                                and fields.get("action") == "RETIRE" else [])
    asked: dict[_Place, bool] = {}
    for fault in _faults(judged, judged, lambda at: "witnesses" in at and at[-1] in ("id", "location"), human):
        part = next((p for p in repeats if fault[0][: len(p)] == p), None)
        if part is None or not (asked[part] if part in asked else asked.setdefault(part, in_force(part))):
            break
    else:
        return None
    if part != _LOST_SET or named:
        return _refusal(*fault)
    return _refusal(*fault) + (
        " You did not name this set: it was found in force, but the chain that the loss goes on from does not hold it."
        if named is False else "") + " Name new witnesses with `--witnesses`."


def genesis_refusal(record: Any, own: Any) -> str | None:
    """The same of a genesis ``record``, or of what a person gave for one. ``own`` is it without its tree scope terms,
    which are not refused for looking random (GR35; R-B3)."""

    fault = next(_faults(record, own, lambda at: True, False), None)
    return None if fault is None else _refusal(*fault, genesis=True)


def incident_refusal(body: Any) -> str | None:
    """Scan incident bodies with the same text rules as genesis, including every displayed field."""

    fault = next(_faults(body, body, lambda at: True, False), None)
    return None if fault is None else _refusal(*fault)


def referenced_records(record: Mapping[str, Any]) -> set[str]:
    """Record identities a record names: its record-typed targets, basis entries and supersessions."""

    out = set(record.get("supersedes") or [])
    target = record.get("target")
    if isinstance(target, Mapping):
        for key in ("record", "realization"):
            if isinstance(target.get(key), str) and target[key].startswith("sha256:"):
                out.add(target[key])
        # a coordination decision names the decision obligations it answers there (reading E32), which step 7
        # checks against the head's derived obligations (Phase F 5b-iii), so they are no record references
        if isinstance(target.get("records"), list) and record.get("kind") != "COORDINATION_DECISION":
            out.update(r for r in target["records"] if isinstance(r, str) and r.startswith("sha256:"))
    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    if record.get("kind") == "EVIDENCE_ASSESSMENT" and isinstance(fields.get("observations"), list):
        for item in fields["observations"]:  # a discriminating reading's observations and failure (reading F109)
            for key in ("observation", "assessment"):
                if isinstance(item, Mapping) and isinstance(item.get(key), str) and item[key].startswith("sha256:"):
                    out.add(item[key])
    for entry in record.get("basis") or []:
        if entry.get("mode") in ("record", "standing") or (entry.get("mode") == "identity"
                                                           and isinstance(entry.get("target"), Mapping)
                                                           and "record" in entry["target"]):
            ref = entry["target"].get("record") if isinstance(entry["target"], Mapping) else None
            if isinstance(ref, str):
                out.add(ref)
    return out


def target_references(record: Mapping[str, Any]) -> tuple[set[str], set[tuple[str, str]], set[tuple[str, ...]]]:
    """The units a record's target names, the ``(unit, revision)`` pairs (an equivalence's revisions, an item or
    spec revision), and the full ``(subject, scope_id, rev)`` triples (a triple target, a gate decision's). Step 2
    checks each existed (Manual §8.3 step 2: "every identity, revision, … target … exists and matches"; reviews
    c80fc6a B1, 4263380 B1: a triple's ``scope_id`` too, so no challenge binds a triple before it exists)."""

    target = record.get("target")
    if not isinstance(target, Mapping):
        return set(), set(), set()
    units: set[str] = set()
    pairs: set[tuple[str, str]] = set()
    triples: set[tuple[str, ...]] = set()
    for key in ("units", "scope"):
        if isinstance(target.get(key), list):
            units.update(u for u in target[key] if isinstance(u, str))
    if isinstance(target.get("unit"), str):
        units.add(target["unit"])
        for key in ("from", "to"):  # an equivalence's revisions (review c9c937d)
            if isinstance(target.get(key), str):
                pairs.add((target["unit"], target[key]))
    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    if isinstance(fields.get("locus"), str):
        units.add(fields["locus"])  # a challenge's locus (review c9c937d)
    triple = target.get("subject") if isinstance(target.get("subject"), Mapping) else target
    if all(isinstance(triple.get(k), str) for k in ("subject", "scope_id", "rev")):
        triples.add((triple["subject"], triple["scope_id"], triple["rev"]))
    if record.get('kind') == 'TASK_RESULT' and record.get('schema') == 2:
        from ssds.ledger.read import missing_inventory
        inventory = (fields.get('slots') or {}).get('missing_records')
        if missing_inventory(inventory):
            targets = [t for entry in inventory['entries'] for t in entry['targets']]
            targets += [resolution['target'] for resolution in inventory['resolutions']]
            triples.update((t['subject'], t['scope_id'], t['rev']) for t in targets)
    for key in ("spec", "objective"):
        named = target.get(key)
        if isinstance(named, Mapping) and isinstance(named.get("unit"), str) and isinstance(named.get("rev"), str):
            pairs.add((named["unit"], named["rev"]))
    for claim in target.get("claim") if isinstance(target.get("claim"), list) else []:  # a realization's (F97)
        if isinstance(claim, Mapping) and isinstance(claim.get("unit"), str) and isinstance(claim.get("rev"), str):
            pairs.add((claim["unit"], claim["rev"]))
    return units, pairs, triples


def referenced_revisions(record: Mapping[str, Any]) -> set[tuple[str, str]]:
    """``(unit, revision)`` pairs a record's ``content`` and ``validity`` basis entries name."""

    out = set()
    for entry in record.get("basis") or []:
        target = entry.get("target")
        if entry.get("mode") in ("content", "validity") and isinstance(target, Mapping):
            if isinstance(target.get("unit"), str) and isinstance(target.get("rev"), str):
                out.add((target["unit"], target["rev"]))
    return out


def referenced_objects(record: Mapping[str, Any], *, gate_cores: bool = True,
                       available_objects: Mapping[str, bytes] | None = None) -> set[str]:
    """The ``LEDGER``-store object digests a record's refs name, and a realization's evaluated outcome, which the
    ledger stores beside it (§17.3; Phase F reading F97)."""

    out = {r["digest"] for r in record.get("refs") or [] if isinstance(r, Mapping) and r.get("store") == "LEDGER"}
    if gate_cores and record.get("kind") == "GATE_DECISION" and is_digest((record.get("target") or {}).get("core")):
        out.add(record["target"]["core"])
    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    if record.get('kind') == 'TASK_RESULT' and record.get('schema') == 2:
        def content_refs(value):
            if isinstance(value, dict):
                if value.get('store') == 'LEDGER' and is_digest(value.get('digest')):
                    yield value['digest']
                else:
                    for item in value.values():
                        yield from content_refs(item)
            elif isinstance(value, list):
                for item in value:
                    yield from content_refs(item)
        out.update(content_refs((fields.get('slots') or {}).get('missing_records')))
    if record.get("kind") == "REALIZATION" and is_digest(fields.get("evaluated")):
        out.add(fields["evaluated"])
    for item in fields.get("observations") or [] if record.get("kind") == "EVIDENCE_ASSESSMENT" else []:
        if isinstance(item, Mapping) and is_digest(item.get("reference")):
            out.add(item["reference"])  # a reading's content reference (F109)
    content = fields.get("content_ref") if record.get("kind") == "HUMAN_DECISION" else None
    if isinstance(content, Mapping) and is_digest(content.get("digest")):
        out.add(content["digest"])  # a human answer's content object (SD-211; gate-lift plan R185)
    if available_objects is not None and record.get('schema') == 2 and record.get('kind') == 'HUMAN_DECISION':
        from ssds.ledger.read import source_links
        _, content = source_links(record, available_objects)
        out.update(ref['digest'] for ref in content if ref.get('store') == 'LEDGER')
    if available_objects is not None and gate_cores and record.get('schema') == 2 \
            and record.get('kind') == 'GATE_DECISION':
        # Only schema-2 records use transitive /1 retention. Admission already
        # binds their version to the in-force schema. Opaque/preview REJECT objects
        # remain valid historical data: no new reconstruction or missing-ref test.
        pending = list(out)
        while pending:
            digest = pending.pop()
            try:
                value = json.loads(available_objects.get(digest, b'null'))
            except (ValueError, TypeError, UnicodeError, RecursionError):
                continue
            if not isinstance(value, dict) or value.get('format') != 'ssds-gate-core/1':
                continue
            refs = set()
            def visit(item):
                if isinstance(item, dict):
                    if item.get('store') == 'LEDGER' and is_digest(item.get('digest')):
                        refs.add(item['digest'])
                    if is_digest(item.get('qualification_ref')):
                        refs.add(item['qualification_ref'])
                    for child in item.values():
                        visit(child)
                elif isinstance(item, list):
                    for child in item:
                        visit(child)
            visit(value)
            new = (refs & available_objects.keys()) - out
            out.update(new)
            pending.extend(new)
    return out


def transformation_named(record: Mapping[str, Any]) -> str | None:
    """The transformation a record names: the frame it declares, or the target of a work judgment or task result
    (catalogue §7.5, §8.3 step 2). A step 2 reference, which a result must have fixed (Phase F 4c-iii)."""

    frame = record.get("frame")
    if isinstance(frame, Mapping) and isinstance(frame.get("transformation"), str):
        return frame["transformation"]
    target = record.get("target")
    if record.get("kind") in ("REVIEW", "CONFORMANCE", "TASK_RESULT") and isinstance(target, Mapping) \
            and isinstance(target.get("transformation"), str):
        return target["transformation"]
    return None


def is_reattestation(state: Any, record: Mapping[str, Any]) -> bool:
    """R46: a ``TASK_RESULT`` bound to ``REVALIDATE`` of a link of ``X``'s result chain, submitting exactly ``X`` (its
    ``B``, ``C`` and ``A``). Derivation's ``reattest`` module owns the chain; Admission reads it."""

    from ssds.derivation import is_reattestation as derived

    return derived(state, record)


def changes_content(state: Any, record: Mapping[str, Any]) -> bool:
    """A result bound to ``REVALIDATE`` of a link of ``X``'s chain that submits another candidate: a content change,
    refused ``REF_TRANSFORMATION`` (the integration design I3; §4.1 "a content change is a new iteration"). A
    records-only answer submits none: a non-``COMPLETE`` one is I3's route to the next iteration (I1 end 4), and every
    one spends the ``REVALIDATE`` task's budget (Astra's W2)."""

    from ssds.derivation import reattests

    return record.get("kind") == "TASK_RESULT" and submits(record.get("target") or {}) \
        and reattests(state, record) is not None and not is_reattestation(state, record)


def _pending_envelope(state: Any, record: Mapping[str, Any], binding: Mapping[str, Any] | None) -> bytes | None:
    """The pending request's binding object, for a not-yet-admitted result whose envelope is not yet stored, when
    its exact digest matches the record's ``binding.envelope``. Step 3 still authenticates it before anything is
    admitted or stored. This reads data, never authority."""

    digest = (record.get("binding") or {}).get("envelope")
    if not isinstance(binding, Mapping) or not isinstance(digest, str) or digest in state.h.objects \
            or record.get("id") in state.records:
        return None
    try:
        if binding_digest(binding) == digest:
            return canonical_json(binding_object(binding))
    except (TypeError, ValueError):
        pass  # malformed request bindings cannot authenticate at step 3
    return None


def producing_context(state: Any, record: Mapping[str, Any], *, binding: Mapping[str, Any] | None = None
                      ) -> tuple[tuple[str, tuple[str, ...] | None, Any] | None, tuple[str, ...]]:
    """The submitted X's (write scope, work key), and authored-value refusal codes (R41; catalogue §7.1): the one
    owner's derivation (``ssds.derivation.context``, F-S24c), given the pending request's binding."""

    from ssds.derivation import producing_context as derive_context

    return derive_context(state, record, pending=_pending_envelope(state, record, binding))

__all__ = ["REASONS", "REASONS_BY_SCHEMA", "SCHEMA2_GATE_REASONS", "reasons_for_schema", "gate_reference_diagnostics", "unread_core", "changes_content", "content_identity", "guarded_member", "is_reattestation", "producing_context", "transformation_named", "record_problems", "referenced_objects",
           "referenced_records", "referenced_revisions", "request_problems", "secret_detected", "verified_objects",
           "genesis_refusal", "lifecycle_refusal"]


def unread_core(data: bytes | None) -> bool:
    """A retained gate core declaring a format other than the source-complete one, such as slice 1's preview. An object
    that declares none has no version to refuse: step 2 cannot reconstruct it."""
    from ssds.derivation import CORE_FORMAT
    try:
        core = json.loads(data) if data is not None else None
    except (ValueError, TypeError, UnicodeError, RecursionError):
        return False
    return isinstance(core, dict) and 'format' in core and core['format'] != CORE_FORMAT


def gate_reference_diagnostics(workflow: Any, record: dict, objects: Mapping[str, bytes]) -> dict[str, list]:
    """S-43 step-2 owner for a new schema-2 /4 ACCEPT.

    Refused historical records are never re-adjudicated through this.
    Details retain distinct showing/minimum failures; no later step is claimed.
    """
    if record.get('schema') != 2 or record['kind'] != 'GATE_DECISION' or record['outcome'] != 'ACCEPT' \
            or workflow.s.h.ruleset(workflow.s.n)['system'] != 'ssds-rules/4':
        return {}
    from ssds.derivation import (reconstruct_gate_core, gate_core_projection, gate_core_basis, gate_material_projection,
                                 Workflow, Support, frame_state)
    from ssds.ledger.qualification import qualify_gate_receipt
    from dataclasses import replace
    try:
        data = objects.get(record['target']['core'])
        if not isinstance(data, bytes):
            raise ValueError('gate core bytes unavailable')
        core = json.loads(data)
        if not isinstance(core, dict):
            raise ValueError('gate core must be an object')
        if canonical_json(core) != data:
            raise ValueError('gate core is not canonical JSON')
        named, expected = reconstruct_gate_core(workflow, core)
        context = core['context']
        if record['frame'] != context['frame'] or record['target']['subject'] != context['subject'] \
                or record['target']['gate'] != context['gate']:
            return {'REF_TARGET': [record['target']]}
        receipt_data = objects.get(context['qualification_ref'])
        if not isinstance(receipt_data, bytes):
            raise ValueError('qualification receipt bytes unavailable')
        if 'sha256:' + hashlib.sha256(receipt_data).hexdigest() != context['qualification_ref']:
            raise ValueError('receipt content identity differs')
        receipt = json.loads(receipt_data)
        if canonical_json(receipt) != receipt_data:
            raise ValueError('qualification receipt is not canonical JSON')
        prefix = replace(named.s.h.chain, entries=named.s.h.chain.entries[:named.s.n + 1])
        qualify_gate_receipt(prefix, receipt, named.s.n, context['head']['digest'])
    except ValueError:
        return {'REF_OBJECT': [record['target']['core']]}
    out = {}
    minimum = gate_core_basis(expected)
    omitted = [entry for entry in minimum if entry not in record['basis']]
    if omitted:
        out['BASIS_MINIMUM'] = omitted
    qualifying = record['fields'].get('qualifying', ()) if record['fields']['qualification'] == 'QUALIFIED' else ()
    unknown = [rid for rid in qualifying if rid not in named.s.records]
    if unknown:
        out['REF_RECORD'] = unknown
    shown = {row['source']['record'] for row in core['missing_records']['sources'] if 'record' in row['source']}
    shown.update(rid for key in ('required_evidence', 'revision_assessments', 'adverse_and_states',
                                 'disclosures', 'earlier_decisions') for rid in core[key]['coverage']['population'])
    unshown = [rid for rid in qualifying if rid in named.s.records and rid not in shown]
    if unshown:
        out['REF_OBJECT'] = unshown
    held = workflow
    if record['frame'] != 'ADMITTED':
        state = frame_state(workflow.s.h, workflow.s.n, record['frame']['transformation'], workflow.s)
        if state is None:
            return {**out, 'REF_TARGET': [record['frame']]}
        held = Workflow(Support(state))
    gate = held.required_gate({'subject': context['subject'], 'gate': context['gate']})
    if gate is None:
        return {**out, 'REF_TARGET': [record['target']]}
    head = {'label': 'QUALIFIED', 'qualification': 'QUALIFIED', 'position': held.s.n,
            'digest': held.s.h.chain.entries[held.s.n].digest}
    fresh = gate_core_projection(held, gate, head, context['qualification_ref'], core['interpretation_ref'])
    if gate_material_projection(expected) != gate_material_projection(fresh):
        out['REF_GATE_SHOWING'] = [gate_material_projection(expected), gate_material_projection(fresh)]
    return out
