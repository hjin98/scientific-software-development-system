"""The closed ledger schema, versions 1 and 2 (catalogue §3.2-§3.6, §21.2).

Every record is a canonical JSON object with the common envelope of §3.2 and
the kind-specific fields under ``fields``. The schema is closed: an unknown
kind, an unknown or missing field, or a value outside its grammar is a
violation (C5). A record's identity is the digest of its canonical JSON
without ``id``.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from ssds.core.api.v1 import canonical_json

SCHEMA_VERSION = 1
READABLE_SCHEMAS = frozenset({1, 2})
SYSTEM_RULESET = "ssds-rules/1"
L8I_RULESET = "ssds-rules/2"
L8KN_RULESET = "ssds-rules/3"
CUTOVER_RULESET = "ssds-rules/4"
# The built /3 mechanisms inherited by the fixture-only cutover successor.
JOINT_FIXTURE_SYSTEMS = frozenset({L8KN_RULESET, CUTOVER_RULESET})
HUMAN_CARRIER_PREFIX = "human-carrier:sha256:"
MODE_INHERITANCE_SYSTEMS = frozenset({L8I_RULESET, L8KN_RULESET, CUTOVER_RULESET})
SUPPORTED_SYSTEMS = MODE_INHERITANCE_SYSTEMS | {SYSTEM_RULESET}

# Every grammar below is matched whole, with fullmatch: `$` alone also matches before a final newline (review FR-A1).
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
UNIT_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,62}(?:\.[a-z0-9][a-z0-9_-]{0,62})*(?:\.~)?$")
ACTOR_RE = re.compile(r"^(?:human|agent|machinery|admission):[\x21-\x7e]{1,200}$")
TOKEN_RE = re.compile(r"^[A-Za-z0-9_.:/@+-]{1,200}$")
TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
NONCE_RE = re.compile(r"^[0-9a-f]{32}$")
SSHSIG_RE = re.compile(r"-----BEGIN SSH SIGNATURE-----\n(?:[A-Za-z0-9+/=]{1,76}\n){1,64}-----END SSH SIGNATURE-----\n?")
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")  # C0, DEL and C1
PATH_BYTES = 4096  # one path's limit, which Manual §25.4 delegates (Phase G plan §3.1 2a)

ACTOR_CLASSES = frozenset({"HUMAN", "AGENT", "MACHINERY", "ADMISSION"})
BASIS_MODES = frozenset({"content", "validity", "execution", "record", "standing", "identity"})
CONSUMPTION_CLASSES = frozenset({"EXACT", "EDITORIAL", "REPRESENTATION", "MIGRATION", "PLAN_CONTROL"})
ENTRY_KINDS = frozenset({"ADMISSION", "ABSORPTION", "LIFECYCLE"})

TIERS = ("support", "challenge", "observation", "admission", "lifecycle")


class SchemaViolation(ValueError):
    """A record or entry outside the closed schema."""


Check = Callable[[Any], bool]


def is_digest(v: Any) -> bool:
    return isinstance(v, str) and bool(DIGEST_RE.fullmatch(v))


def is_commit(v: Any) -> bool:
    return isinstance(v, str) and bool(COMMIT_RE.fullmatch(v))


def is_unit(v: Any) -> bool:
    return isinstance(v, str) and bool(UNIT_RE.fullmatch(v))


def is_token(v: Any) -> bool:
    return isinstance(v, str) and bool(TOKEN_RE.fullmatch(v))


def is_path(v: Any) -> bool:
    """A validated repository-relative path (Manual §25.4; Phase G plan §3.1 2a): ``/``-separated, with no empty,
    ``.`` or ``..`` component (so no leading or trailing ``/``), no backslash or control character, valid UTF-8 of at
    most ``PATH_BYTES`` bytes. Its own grammar, not a token's: a repository path may hold spaces and non-ASCII names.
    Whether it names an entry of the observed tree is Admission's check, not grammar."""

    if not isinstance(v, str) or "\\" in v or CONTROL_RE.search(v):
        return False
    try:
        size = len(v.encode("utf-8"))
    except UnicodeEncodeError:  # a lone surrogate
        return False
    return 0 < size <= PATH_BYTES and all(part not in ("", ".", "..") for part in v.split("/"))


def is_bool(v: Any) -> bool:
    return isinstance(v, bool)


def is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def one_of(*values: str) -> Check:
    allowed = frozenset(values)
    return lambda v: isinstance(v, str) and v in allowed


def list_of(check: Check) -> Check:
    return lambda v: isinstance(v, list) and all(check(x) for x in v)


def optional(check: Check) -> Check:
    return lambda v: v is None or check(v)


def shape(required: Mapping[str, Check], optional_fields: Mapping[str, Check] | None = None) -> Check:
    extra = dict(optional_fields or {})

    def check(v: Any) -> bool:
        if not isinstance(v, dict) or not set(required) <= set(v) or not set(v) <= set(required) | set(extra):
            return False
        return all(c(v[k]) for k, c in required.items()) and all(c(v[k]) for k, c in extra.items() if k in v)

    return check


def is_json_object(v: Any) -> bool:
    return isinstance(v, dict)


TRIPLE = shape({"subject": is_unit, "scope_id": is_digest, "rev": is_digest})
#: Catalogue §3.2's content reference, the envelope's ``refs`` element; a slot's ``{"ref": …}`` and a ``NONE``'s
#: ``because`` take the same predicate (gate-lift plan §4.1, reading R1).
CONTENT_REF = shape({"store": one_of("LEDGER", "REPO", "HOME", "RUNNER"), "digest": is_digest, "media_type": is_token},
                    {"locator": is_token})


_GOVERNANCE_BINDINGS = {"NATIVE": "ruleset", "LEGACY": "protocol"}
_UNBOUND_MODES = frozenset({"UNGOVERNED", "UNCLASSIFIED"})
SUBJECT_MODES = frozenset(_GOVERNANCE_BINDINGS) | _UNBOUND_MODES


def is_governs(v: Any) -> bool:
    return any(shape({"mode": one_of(mode), binding: is_token})(v)
               for mode, binding in _GOVERNANCE_BINDINGS.items())


def is_mode(v: Any) -> bool:
    """A subject's mode (Manual §19.1), closed (D-C7-OBJECTS; Phase G plan GR28): the ``governs`` forms, or
    ``UNGOVERNED`` or ``UNCLASSIFIED`` alone."""

    return is_governs(v) or shape({"mode": one_of(*_UNBOUND_MODES)})(v)


def is_quiescence(v: Any) -> bool:
    """SD-228; 7a-R2: exact typed run identities, never interpreted as paths or commands."""

    member = shape({"run": shape({"kind": one_of("WORKPLAN", "BRANCH", "TASK"),
                                  "locator": lambda x: isinstance(x, str) and 1 <= len(x) <= 4096}),
                    "disposition": one_of("DRAINED", "PINNED", "MIGRATED")})
    if not list_of(member)(v):
        return False
    identities = [(e["run"]["kind"], e["run"]["locator"]) for e in v]
    return len(identities) == len(set(identities))


def is_subject_cutover(fields: Mapping[str, Any]) -> bool:
    """Recognize the new form after closed schema validation, separately from system/legality."""

    return set(fields) == {"subject", "from", "to", "quiescence"}


def is_unit_cutover(fields: Mapping[str, Any]) -> bool:
    """The closed native-entry unit form; activation and geometry are separate."""

    return set(fields) == {"unit", "from", "to", "quiescence"}


def is_baseline(v: Any) -> bool:
    """SD-228/register revision-10 row 1, 7b-iii-R1: the signed resumed-process citation, closed and exact.

    ``public_source`` is required even when it is the literal ``NONE``; ``recovery`` never is. Commits are the
    40/64 lowercase hexadecimal grammar of :func:`is_commit`, with no coercion, normalization or lookup: a branch,
    tag, ``latest``, abbreviated or uppercase hash, null or list refuses. Equal identities keep distinct meanings."""

    return shape({"protocol": is_token, "public_source": lambda x: x == "NONE" or is_commit(x),
                  "recovery": is_commit})(v)


def is_subject_rollback(fields: Mapping[str, Any]) -> bool:
    """The closed whole-subject rollback form (7b-iii-R1), recognized after schema validation."""

    return set(fields) == {"subject", "from", "to", "baseline"}


def is_unit_rollback(fields: Mapping[str, Any]) -> bool:
    """The closed unit rollback form (7b-iii-R1); activation and geometry are separate."""

    return set(fields) == {"unit", "from", "to", "baseline"}


def is_rollback(fields: Mapping[str, Any]) -> bool:
    return is_subject_rollback(fields) or is_unit_rollback(fields)


def rollback_form_refusal(fields: Any) -> str | None:
    """7b-iii-R1's shared shape-plus-semantic-refusal classifier, in S-25/7a's order, for a NATIVE-source envelope
    or a form carrying ``baseline``; ``None`` leaves every other form to its own owner, and to a well-formed rollback.

    Basic closed modes and exclusive subject/unit identity first (else ``None``: the schema reports it); equal modes
    ``SCHEMA_RECORD``; an unequal ``UNCLASSIFIED`` side ``REF_MODE``; two ``NATIVE`` sides ``SCHEMA_RECORD``. From
    ``NATIVE``: target ``UNGOVERNED`` or no baseline ``ENACTMENT_ROLLBACK``, whatever else the fields carry (the
    declared D4 combined-fault order following the ``cutover_gl.record_form`` model, RN9 included); a present
    baseline with an extra member or a malformed baseline ``SCHEMA_RECORD``; then a protocol other than the
    target's ``ENACTMENT_ROLLBACK``. A non-native pair carrying a baseline acquires no form: ``SCHEMA_RECORD``.
    These are refusal envelopes only: the set of persistable records does not grow (:func:`_mode_transition_form_problems`)."""

    if not isinstance(fields, Mapping):
        return None
    identities = [key for key in ("subject", "unit") if key in fields]
    if len(identities) != 1 or not is_unit(fields[identities[0]]) or not is_mode(fields.get("from")) \
            or not is_mode(fields.get("to")):
        return None
    source, target = fields["from"], fields["to"]
    if source["mode"] != "NATIVE" and "baseline" not in fields:
        return None
    if source == target:
        return "SCHEMA_RECORD: from and to must differ"
    if "UNCLASSIFIED" in (source["mode"], target["mode"]):
        return "REF_MODE: UNCLASSIFIED is classified through intake"
    if source["mode"] == target["mode"] == "NATIVE":
        return "SCHEMA_RECORD: a NATIVE-to-NATIVE transition has no form"
    if source["mode"] != "NATIVE":
        return "SCHEMA_RECORD: only a rollback from NATIVE carries a baseline"
    if target["mode"] == "UNGOVERNED":
        return "ENACTMENT_ROLLBACK: no process resumes in an UNGOVERNED subject (Manual §19.1, SD-228)"
    if "baseline" not in fields:
        return "ENACTMENT_ROLLBACK: a rollback from NATIVE names the baseline its process resumes from (SD-228)"
    if set(fields) != {identities[0], "from", "to", "baseline"}:
        return "SCHEMA_RECORD: a rollback is exactly {subject|unit, from, to, baseline}"
    if not is_baseline(fields["baseline"]):
        return "SCHEMA_RECORD: the baseline is exactly {protocol, public_source, recovery}"
    if fields["baseline"]["protocol"] != target["protocol"]:
        return "ENACTMENT_ROLLBACK: the baseline's protocol is the target's (SD-228)"
    return None


UNIT_REV = shape({"unit": is_unit, "rev": is_digest})
RECORD_REF = shape({"record": is_digest})
RECORDS_REF = shape({"records": list_of(is_digest)})
TRANSFORMATION = shape({"transformation": is_digest}, {"item": UNIT_REV})
INTEGRATED = shape({"integrated": one_of("ITEM", "JOINT_INVARIANT", "HIGH_CONSEQUENCE"), "of": is_token,
                    "at": is_digest, "changes": list_of(is_digest)}, {"scope": list_of(is_unit)})
#: S-8's element of the adoption set ``A`` (catalogue §7.1; gate-lift plan R20): the absorption entry that first
#: observed the delta, its ``[unit, field]`` key and the observed value, exactly these three members.
ADOPT_ELEMENT = shape({"absorption": is_digest,
                       "key": lambda v: isinstance(v, list) and len(v) == 2 and all(is_token(k) for k in v),
                       "value": lambda v: True})
TARGET_TYPES: dict[str, Check] = {
    "triple": TRIPLE,
    "transformation": TRANSFORMATION,
    "integrated": INTEGRATED,
    "record": RECORD_REF,
    "records": RECORDS_REF,
    "equivalence": shape({"unit": is_unit, "from": is_digest, "to": is_digest, "class": is_token}),
    "completeness": shape({"scope": list_of(is_unit), "classes": list_of(one_of("DEF", "WARRANT", "GOVERNING", "EXEC", "STRUCT")),
                           "membership": is_digest}, {"analyzer": is_token}),
    "realization": shape({"realization": is_digest, "obligation": is_token}),
    "units": shape({"units": list_of(is_unit)}),
    "unit_rev": UNIT_REV,
    "task": shape({"task": is_token}, {"candidate": is_commit, "transformation": is_digest, "base": is_commit,
                                        "adopts": list_of(ADOPT_ELEMENT)}),
    "obligation": shape({"obligation": is_token}),
    "gate": shape({"gate": is_token, "subject": TRIPLE, "core": is_digest}),
    "spec": shape({"spec": UNIT_REV, "claim": list_of(UNIT_REV)}),
    "contract": shape({"obligation": is_token, "candidate": is_commit}),
    "analyzer": shape({"analyzer": is_token, "inputs": list_of(UNIT_REV)}),
    "content_ref": shape({"digest": is_digest}),
    # a quarantined delta: the absorption entry that first observed the key's value, and the key (SD-69, F21)
    "delta": shape({"absorption": is_digest, "key": list_of(is_token)}),
    # S-2's absorption entry, a foreign change observed as a whole (gate-lift plan R160): a disposition's target and
    # an ``identity`` basis type; ``{record}`` cannot serve, since an absorption is an entry, not a record
    "absorption": shape({"absorption": is_digest}),
    # an admitted INTAKE_OFFER, which a classification or a disposition names (S-4; R153)
    "offer": shape({"offer": is_digest}),
    # an INTAKE_OFFER's own target, the offered commit and its base (R151). ``{commit, base}``, not ``{offer, base}``:
    # no new target has a reference shape as its subset, since the matchers read by key subset (R150)
    "offer_commit": shape({"commit": is_commit, "base": is_commit}),
    # an observed path set, a classification's other target (catalogue §3.4; SD-70)
    "paths": shape({"paths": list_of(is_path)}),
    "custody": shape({"runner": is_token}),
    "loss": shape({"loss": is_digest}),
    "none": lambda v: v is None,
}


@dataclass(frozen=True)
class KindSpec:
    tier: str
    targets: tuple[str, ...]
    outcomes: frozenset[str] | None  # None: the kind has no outcome
    fields: Mapping[str, Check]
    required: frozenset[str] = frozenset()


def _k(tier: str, targets: str, outcomes: str | None, fields: Mapping[str, Check] | None = None,
       required: tuple[str, ...] = ()) -> KindSpec:
    return KindSpec(tier, tuple(targets.split("|")), None if outcomes is None else frozenset(outcomes.split()),
                    dict(fields or {}), frozenset(required))


_REPORT_FIELDS = {"materiality": one_of("ROUTINE", "MATERIAL", "CRITICAL"), "blocking": is_bool}
# Manual/catalogue §15.1 fixes the vocabulary per report kind. Empty reasons remain
# representable: this table constrains supplied reasons, not their cardinality.
REPORT_REASONS = {
    "CHALLENGE": frozenset({"AUTHORITY_DEFECT", "EVIDENCE_DEFECT", "CONFORMANCE_DEFECT", "STRUCTURE_DEFECT"}),
    "FINDING": frozenset({"TENSION", "ANOMALY", "OPPORTUNITY", "DEFECT", "INSPECTABILITY_GAP"}),
    "AMENDMENT_REQUEST": frozenset({"SCOPE_DEVIATION", "MISSING_PREREQUISITE", "INFEASIBLE_CRITERION",
                                    "CONTRACT_DEFECT", "AUTHORITY_DEFECT"}),
    "BLOCKER": frozenset({"PREREQUISITE_UNAVAILABLE", "ENVIRONMENT", "AMBIGUITY"}),
    "HUMAN_QUESTION": frozenset({"DECISION_NEEDED", "CLARIFICATION"}),
}
_LIFECYCLE_TARGET = "none"


# -- result slots (catalogue §13.5; reading E27; gate-lift plan §4.1 L1a, readings R1-R5; SD-145) -----------------

#: The general slots of catalogue §13.5 (SD-153: closed by L1b; their typed forms below).
GENERAL_SLOTS = frozenset(
    {"deviations", "unverified_assumptions", "claims", "findings", "null_envelope", "variant_search", "tension_search",
     "choices", "retention", "delegate_returns", "bidirectional", "o1_content", "revision_assessments",
     "audit_conclusion"})
#: The memory slots of S-10 item 7, typed below.
MEMORY_SLOTS = frozenset({"pem_activation", "historical_applicability", "closeout_learning"})
#: SD-145: a general slot's ``NONE`` reasons; a memory slot's only reason, which no other slot takes. Exact match.
GENERAL_NONE_REASONS = frozenset({"NONE_FOUND", "NONE_MADE", "NOT_APPLICABLE"})
MEMORY_NONE_REASON = "PEM_UNAVAILABLE"
#: The PEM schema owner's entry ids, ``###`` read as exactly three digits (reading R5).
PEM_ENTRY_RE = re.compile(r"^(?:FF|SP|DS|PC|NT)-[0-9]{3}$")
#: S-10 item 1's reader causes, in pipeline order.
PEM_READER_CAUSES = ("NO_ACCEPTED_PUBLICATION", "ABSENT", "UNPARSEABLE", "UNSUPPORTED_SCHEMA", "PARTIAL_COMPOSITION",
                     "CONFLICTING_COMPOSITION")


def _nonempty_string(v: Any) -> bool:
    return isinstance(v, str) and bool(v)


def is_pem_entry(v: Any) -> bool:
    return isinstance(v, str) and bool(PEM_ENTRY_RE.fullmatch(v))


def _closeout(v: Any) -> bool:
    """``{answer, reasoning, proposal}``, the ``proposal`` present iff the answer is ``UPDATE_PROPOSED``."""

    if not shape({"answer": one_of("NOT_MATERIAL", "NO_UPDATE", "UPDATE_PROPOSED"), "reasoning": CONTENT_REF},
                 {"proposal": CONTENT_REF})(v):
        return False
    return ("proposal" in v) == (v["answer"] == "UPDATE_PROPOSED")


#: S-10 item 2's assessment occasion keys (one per assessment row of Manual §16.11 (b)'s table; ``policy:<trigger>``
#: names a policy trigger); `pem_activation` holds "one answer per fired assessment occasion" (§16.11 (c)).
#: Only assessment occasions are answered: the binding row's effect is "memory activated" (§16.11 (b), (c)).
OCCASIONS = frozenset({"migration", "mature_change", "revert_restoration", "recurrence"})
#: C1 (SD-147): the closed ``[pem] triggers`` list, whose only member is ``tag_match`` (a non-empty tag-match
#: candidate set); its occasion key is ``policy:tag_match``. There is no rule language (§5.1).
PEM_TRIGGERS = frozenset({"tag_match"})


def is_occasion(v: Any) -> bool:
    """An assessment occasion key; ``policy:<trigger>`` only for a trigger policy can name (C1 tightens R8)."""

    return isinstance(v, str) and (v in OCCASIONS or (v.startswith("policy:") and v[len("policy:"):] in PEM_TRIGGERS))


def _activations(v: Any) -> bool:
    return isinstance(v, list) and bool(v) and all(
        shape({"occasion": is_occasion, "activates": is_bool, "reason": CONTENT_REF})(e) for e in v)


_MATERIALITY = one_of("ROUTINE", "MATERIAL", "CRITICAL")
#: A detected breach's marker when it names no unit (``conformance.py``): ``<FAMILY.template>`` for a template's
#: breach, ``<path>`` for a changed path no unit owns (``_t_boundary_write_scope``).
_TEMPLATE_MARKER_RE = re.compile(r"^<[A-Z][A-Z_]*\.[A-Za-z][A-Za-z_]*>$")
#: A UCUM expression's characters (``analyzers/units.py``: prefixes, exponents, ``%``, ``10*n``, ``[in_i]``), no
#: whitespace and no ``{annotation}``, which is free text; Admission requires the analyzer's subset (step 7).
_UCUM_RE = re.compile(r"^[A-Za-z0-9_%*.^/()\[\]'+-]{1,64}$")


def _deviation_unit(u: Any) -> bool:
    if is_unit(u) or (isinstance(u, str) and bool(_TEMPLATE_MARKER_RE.fullmatch(u))):
        return True
    return isinstance(u, str) and u.startswith("<") and u.endswith(">") and is_path(u[1:-1])


_DECIMAL_RE = re.compile(r"^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?$")
_DTYPE_RE = re.compile(r"^(?:float|int|uint|complex|bfloat)(?:8|16|32|64|128|256)$")


def _tolerance(v: Any) -> bool:
    """An integer, or a decimal number written as a string (a record holds no float, ``core.jcs``): ``1e-6``."""

    return is_int(v) or (isinstance(v, str) and len(v) <= 32 and bool(_DECIMAL_RE.fullmatch(v)))


def _precision(v: Any) -> bool:
    """A count of significant digits, or a machine type such as ``float64``."""

    return is_int(v) or (isinstance(v, str) and bool(_DTYPE_RE.fullmatch(v)))


def _finding(v: Any) -> bool:
    """A finding (§13.5): its narrative by reference, its materiality, and what its readers read: the ``units`` and
    item ``obligation`` it names (``items.out_of_scope``), the ``part`` it names (``items`` partition), and, for an
    earlier review's finding it reports on, ``of`` with ``status`` (``briefing._resolved``), the two together."""

    if not shape({"finding": CONTENT_REF, "materiality": _MATERIALITY},
                 {"units": lambda u: isinstance(u, list) and bool(u) and all(is_unit(x) for x in u),
                  "obligation": is_token, "part": is_int, "of": is_digest,
                  "status": one_of("OPEN", "RESOLVED")})(v):
        return False
    return ("of" in v) == ("status" in v)


def _listed(check: Check) -> Check:
    return lambda v: isinstance(v, list) and all(check(x) for x in v)


#: SD-153 (C5 (iii) (a)): each general slot a reader reads typed takes its readers' closed object, narrative only by
#: content reference; a slot absent here takes only ``{"ref": …}`` or ``{"none": …}``.
_GENERAL_TYPED: dict[str, Check] = {
    "deviations": _listed(shape({"unit": _deviation_unit}, {"because": CONTENT_REF})),
    "claims": _listed(shape({"claim": CONTENT_REF},
                            {"records": list_of(is_digest), "unit": lambda u: isinstance(u, str) and bool(_UCUM_RE.fullmatch(u)),
                             "tolerance": _tolerance,
                             "precision": _precision})),
    "findings": _listed(_finding),
    "delegate_returns": _listed(_finding),
    "revision_assessments": _listed(shape({"subject": is_unit, "rev": is_digest, "assessment": CONTENT_REF})),
}

#: S-10 item 7's typed forms; R4's ``pem_basis`` identities are non-empty strings, compared by equality downstream.
_MEMORY_TYPED: dict[str, Check] = {
    "pem_activation": _activations,
    "historical_applicability": shape(
        {"has": CONTENT_REF,
         "pem_basis": shape({"accepted_project_state": _nonempty_string, "accepted_pem": _nonempty_string,
                             "candidate_overlay_semantic_candidate": _nonempty_string}),
         "dispositions": list_of(shape({"id": is_pem_entry,
                                        "disposition": one_of("APPLICABLE", "NOT_APPLICABLE", "REVIEW_REQUIRED")}))},
        {"widened_search": is_bool}),
    "closeout_learning": _closeout,
}


def slot_value_ok(slot: str, value: Any) -> bool:
    """One slot's value in its closed form: ``{"none": <reason>}`` with an optional ``because`` content reference;
    on a general slot, ``{"ref": <content reference>}``; or the slot's typed value, where it has one (SD-153). An object with a ``none`` or ``ref``
    member is one of the first two forms or nothing: any other member refuses it, never making it a typed value."""

    memory = slot in MEMORY_SLOTS
    if not memory and slot not in GENERAL_SLOTS:
        return False
    if value in (None, "", [], {}):
        return True  # empty, read as unanswered (E27; SD-145: "An unanswered part stays empty"), on every slot
    if isinstance(value, dict) and ("none" in value or "ref" in value):
        if "none" in value and set(value) <= {"none", "because"}:
            reason = value["none"]
            if not isinstance(reason, str):
                return False
            closed = reason == MEMORY_NONE_REASON if memory else reason in GENERAL_NONE_REASONS
            return closed and ("because" not in value or CONTENT_REF(value["because"]))
        return not memory and set(value) == {"ref"} and CONTENT_REF(value["ref"])
    typed = _MEMORY_TYPED.get(slot) if memory else _GENERAL_TYPED.get(slot)
    return typed is not None and typed(value)


def is_slots(v: Any) -> bool:
    return isinstance(v, dict) and all(isinstance(k, str) and slot_value_ok(k, x) for k, x in v.items())


MISSING_CLASSES = frozenset({"NON_MATERIAL_LIMITATION", "MATERIAL_UNCERTAINTY", "BLOCKER",
                             "PROVISIONAL_CONTINUATION", "PROSPECTIVE_RETENTION_TRIGGER"})


def source_ref(v: Any) -> bool:
    return any(shape({tag: check})(v) for tag, check in
               (("record", is_digest), ("task", is_token), ("obligation", is_token)))


def gap_ref(v: Any) -> bool:
    return shape({"result": is_digest, "entry": is_token})(v)


def resolution_ref(v: Any) -> bool:
    return any(shape({tag: is_digest, "resolution": is_token})(v) for tag in ("result", "answer"))


def _unique_typed(v: Any, check: Check, *, nonempty: bool = False) -> bool:
    return isinstance(v, list) and (bool(v) or not nonempty) and all(check(x) for x in v) \
        and len({canonical_json(x) for x in v}) == len(v)


def missing_gap(v: Any) -> bool:
    missing = lambda x: shape({"record": is_digest})(x) or shape({"expected": shape(
        {"anchor": source_ref, "locator": CONTENT_REF, "digest": optional(is_digest)})})(x)
    return shape({"id": is_token, "targets": lambda x: _unique_typed(x, TRIPLE, nonempty=True),
                  "missing": missing, "class": one_of(*MISSING_CLASSES), "reason": CONTENT_REF,
                  "continuation": optional(is_digest)})(v)


def missing_resolution(v: Any) -> bool:
    if not shape({"id": is_token, "gap": gap_ref, "target": TRIPLE,
                  "action": one_of("RECOVERED", "NOT_APPLICABLE", "RECLASSIFY"),
                  "evidence": lambda x: _unique_typed(x, is_digest, nonempty=True), "reason": CONTENT_REF,
                  "replaces": lambda x: _unique_typed(x, resolution_ref)},
                 {"class": one_of(*MISSING_CLASSES)})(v):
        return False
    return ("class" in v) == (v["action"] == "RECLASSIFY")


def missing_inventory(v: Any) -> bool:
    coverage = shape({"state": one_of("COMPLETE", "PARTIAL", "UNKNOWN"),
                      "examined": lambda x: _unique_typed(x, source_ref),
                      "unexamined": lambda x: _unique_typed(x, CONTENT_REF), "basis": CONTENT_REF})
    if not shape({"coverage": coverage, "entries": list_of(missing_gap),
                  "resolutions": list_of(missing_resolution)})(v):
        return False
    if (v["coverage"]["state"] == "COMPLETE") != (not v["coverage"]["unexamined"]):
        return False
    return all(len({x["id"] for x in v[key]}) == len(v[key]) for key in ("entries", "resolutions"))


def missing_records_value_ok(v: Any) -> bool:
    """A14's unanswered/typed boundary; NONE and narrative never answer this duty."""
    if v in (None, "", [], {}):
        return True
    if isinstance(v, dict) and ("none" in v or "ref" in v):
        return slot_value_ok("claims", v)
    return missing_inventory(v)


def is_memory_uncertainty(v: Any) -> bool:
    """SD-146: ``{obligation, cause}``, the obligation in the binding's obligation grammar (a token)."""

    return shape({"obligation": is_token, "cause": one_of(*PEM_READER_CAUSES)})(v)


#: Genesis ``repositories`` (SD-146; Manual §19.9): exact locators within GR35's bounds for a ``git`` pin's
#: repository identity (``content/manifest.py`` ``parse_pin``, which ``ledger`` may not import): non-empty, at most
#: 512 characters, no C0, DEL or C1 control character, no URL user information. Never normalized.
LOCATOR_MAX = 512
_USERINFO_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://[^/?#]*@")


def is_repository_locator(v: Any) -> bool:
    return (isinstance(v, str) and 0 < len(v) <= LOCATOR_MAX and not CONTROL_RE.search(v)
            and not _USERINFO_RE.match(v))


def is_repositories(v: Any) -> bool:
    """A non-empty list of unique locators: absent is the one spelling of "none declared"."""

    return isinstance(v, list) and bool(v) and all(is_repository_locator(x) for x in v) and len(set(v)) == len(v)


def is_fork_repositories(v: Any) -> bool:
    """A ``PROJECT_FORK``'s mandatory list (gate-lift plan R158): ``is_repositories``' locator rules, with the empty
    list allowed, the fork's explicit statement that it answers for no repository yet. Absence cannot mean "none"
    here, since the member is required."""

    return v == [] or is_repositories(v)


def _unique_nonempty(check: Check) -> Check:
    """A non-empty list of unique members, each ``check``'s (R9's rule: absence is the one spelling of "none")."""

    return lambda v: isinstance(v, list) and bool(v) and all(check(x) for x in v) and len(set(v)) == len(v)


#: R159: a consultation's closed reasons, beside ``REPORT_REASONS``; at most one, on a NOT_ACCEPTED without ``of``.
#: ``NO_SINGLE_SUBJECT`` also covers a path that is absent or ungoverned at the commit.
CONSULTATION_REASONS = frozenset({"REPOSITORY_NOT_DECLARED", "COMMIT_NOT_HELD", "NO_SINGLE_SUBJECT"})
#: R155: a status record's statuses (A11 §4.6), on the subject triple only.
RECONSTRUCTION_STATUSES = ("OPAQUE", "PARTIAL", "RECONSTRUCTED")

KINDS: dict[str, KindSpec] = {
    # support tier
    "ACCEPTANCE": _k("support", "triple", "PASS FAIL"),
    # SD-146: a passing review may record the memory uncertainty it passed under (S-10 item 1's causes)
    "REVIEW": _k("support", "transformation|triple|integrated", "PASS NO_PASS",
                 # R154: the offered paths a transformation's passing review accepts (S-4), until L8l reads them
                 {"memory_uncertainty": is_memory_uncertainty, "offer_acceptance": _unique_nonempty(is_path)}),
    "CONFORMANCE": _k("support", "transformation", "CONFORMANT NONCONFORMANT"),
    "EQUIVALENCE": _k("support", "equivalence", "EQUIVALENT NOT_EQUIVALENT"),
    "COMPLETENESS": _k("support", "completeness", "COMPLETE INCOMPLETE"),
    "EVIDENCE_ASSESSMENT": _k("support", "realization", "PASS FAIL INCONCLUSIVE",
                              {"mode": one_of("ORDINARY", "DISCRIMINATING"), "reading": UNIT_REV,
                               "failing_outputs": list_of(is_token), "observations": list_of(is_json_object)},
                              ("mode", "reading")),
    "IMMATERIALITY": _k("support", "records", "IMMATERIAL"),
    "PLAN_ACCEPTANCE": _k("support", "units", "ACCEPTED REJECTED", {"objective": UNIT_REV, "items": list_of(UNIT_REV)},
                          ("objective", "items")),
    # SD-69: catalogue §3.4's targets with a delta beside content_ref (units dropped) and §18.3's dispositions;
    # SD-70: a classification names an observed path set or a quarantined delta, as §3.4 says
    # R153: an admitted offer is each intake kind's third target; R160: S-2's absorption replaces the observed
    # content target (``content_ref``) on a disposition, SD-70's "delta or content_ref" superseded by S-2's row
    "INTAKE_CLASSIFICATION": _k("support", "paths|delta|offer", "PROPOSED", {"kind": is_token}),
    "INTAKE_DISPOSITION": _k("support", "delta|offer|absorption",
                             "ABSORB RECONCILE SPLIT ARCHIVE RETAIN_AS_EVIDENCE MARK_GENERATED QUARANTINE REJECT "
                             "DISPOSABLE", {"paths": list_of(is_path)}),
    "LEGACY_ACCEPTANCE": _k("support", "triple", "IMPORTED", {"legacy": list_of(is_token)}),
    # schema 1 corrected in place for both external kinds (SD-127; Phase G plan §3.7 8b, GR37)
    "EXTERNAL_ACCEPTANCE": _k("support", "triple", "IMPORTED"),
    # R155: S-5's status form on the subject triple, ``status`` required there and refused on units
    "RECONSTRUCTION_PROPOSAL": _k("support", "units|triple", "PROPOSED PROVISIONAL UNKNOWN",
                                  {"status": one_of(*RECONSTRUCTION_STATUSES)}),
    # the §12.3 roles' outcomes; INCOMPLETE is a conformance class, never an outcome (S-9; SD-153)
    "TASK_RESULT": _k("support", "task", "COMPLETE PARTIAL BLOCKED INFEASIBLE FOUND NONE_FOUND INCONCLUSIVE",
                      # slots closed by L1a (SD-145; gate-lift plan §4.1); R152: the offers a result names (S-4)
                      {"slots": is_slots, "offers": _unique_nonempty(is_digest)}),
    "FINDING": _k("support", "units|records", None, _REPORT_FIELDS, ("materiality",)),
    "AMENDMENT_REQUEST": _k("support", "units|records", None, _REPORT_FIELDS, ("materiality",)),
    "BLOCKER": _k("support", "units|records", None, _REPORT_FIELDS, ("materiality",)),
    "HUMAN_QUESTION": _k("support", "units|records", None, _REPORT_FIELDS, ("materiality",)),
    "COORDINATION_DECISION": _k("support", "records|units", "RESOLVE_LOCAL AMEND CHALLENGE ESCALATE DECLINE PARTITION",
                                {"tasks": list_of(is_token)}),
    "MATERIALITY_RECLASSIFICATION": _k("support", "record", "ROUTINE"),
    # SD-211 (gate-lift plan R185): one closed optional member, the answer's content object; which outcomes carry it,
    # and that only ssds-rules/3 admits it, are Admission's step-1 rules (``content_ref_problems``)
    "HUMAN_DECISION": _k("support", "obligation", "ACKNOWLEDGE ANSWER ACCEPT REJECT REDIRECT MOOT",
                         {"content_ref": shape({"digest": is_digest})}),
    "GATE_DECISION": _k("support", "gate", "ACCEPT REJECT",
                        {"adequacy": one_of("ADEQUATE", "INADEQUATE"),
                         "qualification": one_of("UNQUALIFIED", "QUALIFIED"), "qualifying": list_of(is_digest)},
                        ("adequacy", "qualification")),
    "PRODUCT_SCOPE_ACCEPTANCE": _k("support", "unit_rev", "ACCEPTED REJECTED"),
    "LINEAGE_ATTESTATION": _k("support", "record", "HUMAN_ATTESTED_FRESH"),
    "NON_AUTHORSHIP_ATTESTATION": _k("support", "record", "NOT_AUTHOR"),
    # challenge tier
    "CHALLENGE": _k("challenge", "record|triple", None,
                    {"blocking": is_bool, "serious": is_bool, "inquiry": one_of("EXPLORATORY", "CONFIRMATORY"),
                     "locus": optional(is_unit), "materiality": one_of("ROUTINE", "MATERIAL", "CRITICAL")},
                    ("blocking", "serious", "inquiry")),
    "ADJUDICATION": _k("challenge", "record", "UPHELD DISMISSED"),
    "WITHDRAWAL": _k("challenge", "record", None),
    # §10.5: the continuation scope is a closed set of subjects and items, the obligation kinds that may
    # discharge provisionally, and whether descendants created later inherit it (default no).
    "RISK_OVERRIDE": _k("challenge", "record", None,
                        {"continuation": shape({"subjects": list_of(is_unit), "items": list_of(is_unit),
                                                "kinds": list_of(is_token)}, {"inherit": is_bool})},
                        ("continuation",)),
    "CONTINUITY_ATTESTATION": _k("challenge", "loss", None,
                                 {"scope_form": one_of("COMPLEMENT", "EXPLICIT"), "listed": list_of(is_token),
                                  "evidence": list_of(is_digest)}, ("scope_form", "listed")),
    # observation tier
    "REALIZATION": _k("observation", "spec", "COMPLETE INCOMPLETE",
                      {"execution": is_json_object, "configuration": is_json_object, "evaluated": optional(is_digest)},
                      ("execution",)),
    "CHECK_EXECUTION": _k("observation", "contract", "CLEAN SIGNAL VIOLATION",
                          # SD-79, SD-153: the template's parameters, which Admission matches to the contract's (R22)
                          {"template": is_token, "tool": is_token,
                           "params": lambda v: isinstance(v, dict) and all(is_token(k) for k in v)}, ("template",)),
    "EXTERNAL_CONSULTATION": _k("observation", "triple", "ACCEPTED NOT_ACCEPTED FORK ROLLBACK RETIRED UNQUALIFIED",
                                # R159: the repository read (S-6) and S-7's newer accepted triple, each optional
                                {"ledger": is_digest, "checkpoints": list_of(is_digest), "head": is_digest, "of": TRIPLE,
                                 "repository": is_repository_locator, "newer": TRIPLE},
                                ("ledger", "checkpoints")),
    "ANALYZER_OUTPUT": _k("observation", "analyzer", None, {"output": is_digest}, ("output",)),
    "AVAILABILITY": _k("observation", "content_ref", "AVAILABLE UNAVAILABLE"),
    "CUSTODY_ENUMERATION": _k("observation", "custody", None, {"runs": list_of(is_digest)}, ("runs",)),
    # R151: S-4's offer of a commit, a human's (R3) or the Dispatcher's (R0), never an agent's; no outcome
    "INTAKE_OFFER": _k("observation", "offer_commit", None),
    # lifecycle tier (the record carried by a LIFECYCLE entry)
    "GENESIS": _k("lifecycle", _LIFECYCLE_TARGET, None,
                  {"project": is_token, "ledger_id": is_unit, "location": is_json_object,
                   "trust_roots": is_json_object, "witnesses": is_json_object, "structure": is_json_object,
                   "modes": is_json_object, "baseline_commit": is_commit, "deployment_class": one_of("LOCAL_TRUST", "TEAM", "HARDENED"),
                   "manifest_path": is_token, "policy_path": is_token, "approval": is_json_object,
                   "repositories": is_repositories},  # optional (SD-146)
                  ("project", "ledger_id", "location", "trust_roots", "witnesses", "structure", "modes",
                   "baseline_commit", "deployment_class", "manifest_path", "policy_path", "approval")),
    # ``doctrine`` pins the SSDP version and immutable public-source commit of native briefs (§16.9, §28;
    # Phase E reading E37); optional, so an adoption without one renders no native doctrine text
    "RULESET_ADOPTION": _k("lifecycle", _LIFECYCLE_TARGET, None,
                           {"system": is_token, "policy": is_digest, "analyzers": list_of(is_token),
                            "doctrine": shape({"version": is_token, "source": is_commit})},
                           ("system", "policy", "analyzers")),
    "SCHEMA_MIGRATION": _k("lifecycle", _LIFECYCLE_TARGET, None, {"to": is_int, "rules": is_json_object}, ("to", "rules")),
    # R157 plus 7a-R2: closed non-native forms and the subject cutover form (one form exactly)
    "MODE_TRANSITION": _k("lifecycle", _LIFECYCLE_TARGET, None,
                          {"subject": is_unit, "mode": is_mode, "unit": is_unit, "from": is_mode, "to": is_mode, "quiescence": is_quiescence,
                           "baseline": is_baseline}),
    "LEGACY_RELEASE": _k("lifecycle", _LIFECYCLE_TARGET, None, {"scope": _unique_nonempty(is_unit)}, ("scope",)),
    "KEY_LIFECYCLE": _k("lifecycle", _LIFECYCLE_TARGET, None,
                        {"action": one_of("REGISTER", "ROTATE", "RETIRE", "COMPROMISED"), "key": is_json_object,
                         "from_position": is_int, "outstanding": list_of(is_digest)}, ("action", "key")),
    "TRUST_MECHANISM_CHANGE": _k("lifecycle", _LIFECYCLE_TARGET, None, {"mechanism": is_json_object}, ("mechanism",)),
    "PROJECT_FORK": _k("lifecycle", _LIFECYCLE_TARGET, None, {"project": is_token, "repositories": is_fork_repositories},
                       ("project", "repositories")),  # R158: required, and may be empty
    # R158: S-6's declared repository identities, non-empty (R9's rule)
    "REPOSITORY_IDENTITY": _k("lifecycle", _LIFECYCLE_TARGET, None, {"repositories": is_repositories},
                              ("repositories",)),
    "REPLICA_REDESIGNATION": _k("lifecycle", _LIFECYCLE_TARGET, None, {"location": is_json_object}, ("location",)),
    "WITNESS_SET_REDESIGNATION": _k("lifecycle", _LIFECYCLE_TARGET, None, {"witnesses": is_json_object, "continues_from": is_digest},
                                    ("witnesses", "continues_from")),
    "LEDGER_LOSS": _k("lifecycle", _LIFECYCLE_TARGET, None,
                      {"retained": is_json_object, "abandoned": list_of(is_json_object), "report": is_digest,
                       "controls": is_json_object}, ("retained", "abandoned", "report", "controls")),
    "FORK_RESOLUTION": _k("lifecycle", _LIFECYCLE_TARGET, None, {"abandoned": list_of(is_json_object)}, ("abandoned",)),
    "LINEAGE_MIGRATION": _k("lifecycle", _LIFECYCLE_TARGET, None, {"predecessor": is_json_object}, ("predecessor",)),
    "LINEAGE_RETIREMENT": _k("lifecycle", _LIFECYCLE_TARGET, None, {"successor": is_json_object}, ("successor",)),
    "REDACTION_NOTICE": _k("lifecycle", _LIFECYCLE_TARGET, None, {"objects": list_of(is_digest)}, ("objects",)),
}

#: The ADMISSION and ABSORPTION kinds are entry kinds, carried in an entry's own sections (§21.2).
CHALLENGE_TIER = frozenset(k for k, s in KINDS.items() if s.tier == "challenge")
SUPPORT_TIER = frozenset(k for k, s in KINDS.items() if s.tier == "support")
OBSERVATION_TIER = frozenset(k for k, s in KINDS.items() if s.tier == "observation")
LIFECYCLE_TIER = frozenset(k for k, s in KINDS.items() if s.tier == "lifecycle")
RECOVERY_LIFECYCLE = frozenset({"LEDGER_LOSS", "FORK_RESOLUTION", "WITNESS_SET_REDESIGNATION",
                                "REPLICA_REDESIGNATION", "LINEAGE_RETIREMENT"})


def _holds(required: Mapping[str, Check]) -> Check:
    """An object with at least these members, each within its check."""

    return lambda v: isinstance(v, dict) and all(name in v and check(v[name]) for name, check in required.items())


def _is_text(v: Any) -> bool:
    return isinstance(v, str)


def _is_number(v: Any) -> bool:
    return isinstance(v, int) and v >= 0  # ``true`` equals 1, for Admission too, which compares what it recomputes


#: A witness set as it is written (catalogue §23.3). Whether it is a sound one is ``WitnessModel.validate``'s to say.
WITNESS_SET = _holds({"class": _is_text, "N": _is_number, "q_a": _is_number, "r": _is_number, "f": _is_number,
                      "witnesses": list_of(_holds({"id": _is_text, "kind": _is_text, "location": _is_text}))})
#: One head that a recovery record abandons, with its admission status (catalogue §23.6).
ABANDONED = _holds({"position": _is_number, "digest": _is_text, "status": _is_text})
#: What the readers take from inside a recovery record and a retirement, whose objects the closed schema leaves open.
_TAKEN: dict[str, dict[str, Check]] = {
    "LEDGER_LOSS": {"retained": lambda v: isinstance(v, dict) and _is_number(v.get("position", 0)),
                    "abandoned": list_of(ABANDONED), "controls": _holds({"witnesses": WITNESS_SET})},
    "FORK_RESOLUTION": {"abandoned": list_of(ABANDONED)},
    "WITNESS_SET_REDESIGNATION": {"witnesses": WITNESS_SET},
    "LINEAGE_RETIREMENT": {"successor": _holds({"ledger_id": _is_text, "genesis_digest": _is_text})},
}


def nested_violations(record: Mapping[str, Any]) -> list[str]:
    """What is missing, or of another type, inside a stored lifecycle ``record`` where its readers take it (Phase H
    HR27). Admission recomputes these objects whole, so no record it admits has such a fault; an earlier build of
    H1d took a witness ``id`` that is no text from the person who named the set."""

    taken = _TAKEN.get(record["kind"], {})
    return [f"kind field {name} does not hold what is read in it" for name, check in taken.items()
            if not check(record["fields"].get(name))]


_ENVELOPE_REQUIRED: dict[str, Check] = {
    "id": is_digest,
    "kind": lambda v: isinstance(v, str) and v in KINDS,
    "schema": lambda v: v == SCHEMA_VERSION,
    "ruleset": shape({"system": is_token, "policy": is_digest, "analyzers": is_digest}),
    "actor": lambda v: isinstance(v, str) and bool(ACTOR_RE.fullmatch(v)),
    "actor_class": lambda v: isinstance(v, str) and v in ACTOR_CLASSES,
    "frame": lambda v: v == "ADMITTED" or is_frame(v),
    "target": lambda v: True,  # checked per kind
    "basis": lambda v: isinstance(v, list),
    "outcome": lambda v: v is None or isinstance(v, str),
    "reason": list_of(is_token),
    "supersedes": list_of(is_digest),
    "binding": optional(shape(
        {"task": is_token, "obligation": is_token, "role": is_token, "lineage": list_of(is_token),
         "lineage_class": one_of("ATTESTED_FRESH", "HUMAN_ATTESTED_FRESH", "UNKNOWN")},
        {"item": lambda v: shape({"unit": is_unit, "rev": is_digest})(v)
         or shape({"system": is_token, "version": is_token})(v),  # SD-77: a system contract id, in place
         "item_key": is_digest, "write_scope": list_of(is_unit),
         "envelope": is_digest})),
    "governs": is_governs,
    "provenance": lambda v: v is None or _PROVENANCE(v),
    "refs": list_of(CONTENT_REF),
    "recorded_at": lambda v: isinstance(v, str) and bool(TIMESTAMP_RE.fullmatch(v)),
    "fields": is_json_object,
}

#: Execution provenance (§3.2, C7; Phase F reading F125): ``null`` or a non-empty object of typed members, never
#: narrative, which belongs in a referenced object. Catalogue §3.2's members, and those the program's producers stamp:
#: a judge's audit facts (``dispatcher.judge_provenance``), a runner's run and report nonces (``dispatcher.realize``),
#: a resubmission's citation (``admission.request``) and a lifecycle record's human approval (``admission.engine``).
_PROVENANCE_MEMBERS: dict[str, Check] = {
    "route": is_token,
    "harness": is_token,
    "model_family": optional(is_token),
    "model": optional(is_token),
    "attempt": lambda v: is_int(v) and v < 2**31,
    "toolchain": optional(is_token),
    "judge": shape({"lineage_class": one_of("ATTESTED_FRESH", "HUMAN_ATTESTED_FRESH", "UNKNOWN"), "route": is_token,
                    "model_family": optional(is_token), "toolchain": optional(is_token)}),
    "run": lambda v: isinstance(v, str) and bool(NONCE_RE.fullmatch(v)),
    "report": lambda v: isinstance(v, str) and bool(NONCE_RE.fullmatch(v)),
    "reissue_of": is_digest,
    "approval": shape({"actor": lambda v: isinstance(v, str) and v.startswith("human:") and bool(ACTOR_RE.fullmatch(v)),
                       "signature": lambda v: isinstance(v, str) and bool(SSHSIG_RE.fullmatch(v))}),
    # R151: an INTAKE_OFFER's producer facts, the Dispatcher's task or a human's repository locator (GR35's bounds),
    # each on that kind only (``_offer_provenance_problems``)
    "task": is_token,
    "locator": is_repository_locator,
}
_PROVENANCE = lambda v: bool(v) and shape({}, _PROVENANCE_MEMBERS)(v)  # noqa: E731 - one check among the table's


_BASIS_TARGET = {
    "content": UNIT_REV,
    "validity": UNIT_REV,
    "execution": is_json_object,
    "record": RECORD_REF,
    "standing": RECORD_REF,
    # R160: S-2's absorption is an identity type
    "identity": lambda v: RECORD_REF(v) or TRIPLE(v) or UNIT_REV(v) or TARGET_TYPES["delta"](v)
    or TARGET_TYPES["absorption"](v),
}


def _basis_entry_ok(entry: Any) -> bool:
    if not isinstance(entry, dict) or not {"mode", "target", "class"} <= set(entry) <= {"mode", "target", "class", "role"}:
        return False
    mode = entry["mode"]
    if not isinstance(mode, str) or mode not in BASIS_MODES or not _BASIS_TARGET[mode](entry["target"]):
        return False
    cls = entry["class"]
    if not (isinstance(cls, str) and (cls in CONSUMPTION_CLASSES or (cls.startswith("CONSUMER:") and is_token(cls)))):
        return False
    return entry.get("role") in (None, "BEFORE", "OUTPUT", "CONTEXT")


_REBASE_FRAME = ("base", "candidate", "adopts", "rebases")


def is_frame(v: Any) -> bool:
    """A frame names its transformation, and a rebase frame also carries ``(B', C', A')`` and the transformation it
    rebases, all four together (catalogue §8.3 step 2; SD-69 Q-F6 (iii))."""

    extra = set(v) - {"transformation"} if isinstance(v, dict) else set()
    if extra and extra != set(_REBASE_FRAME):
        return False
    return shape({"transformation": is_digest}, {"base": is_commit, "candidate": is_commit,
                                                 "adopts": list_of(ADOPT_ELEMENT), "rebases": is_digest})(v)


def record_id(record: Mapping[str, Any]) -> str:
    body = {k: v for k, v in record.items() if k != "id"}
    return "sha256:" + hashlib.sha256(canonical_json(body)).hexdigest()


def transformation_id(base: str, candidate: str, adopts: Any = ()) -> str:
    """``id(X) = sha256("ssds.transformation.v1" ‖ B ‖ C ‖ JCS(sorted A))`` (catalogue §7.1). ``‖`` is byte
    concatenation, ``B`` and ``C`` the commits' ASCII hex (fixed-length, so unambiguous), and ``A`` the task
    result's ``adopts`` elements, S-8's ``{absorption, key, value}`` each, hashed as they are (R20: a ``{key,
    value}`` projection would conflate two runs of one key), a set: duplicates removed and sorted by their own
    canonical JSON (review 2280eae); an empty ``A`` is ``[]``."""

    unique = {canonical_json(e): e for e in (dict(a) for a in adopts)}
    elements = [unique[k] for k in sorted(unique)]
    data = b"ssds.transformation.v1" + base.encode("ascii") + candidate.encode("ascii") + canonical_json(elements)
    return "sha256:" + hashlib.sha256(data).hexdigest()


def submits(target: Any) -> bool:
    """A task result's target submits the transformation it names: it carries ``B`` and ``C`` and names exactly
    §7.1's ``id(B, C, A)``, every element of ``A`` S-8's form (R20). The one predicate for the first
    submitting result, total over schema-valid data (reviews 2280eae B1, 64a0330 B1, B3): a result naming
    another candidate's identity fixes nothing, claims no enactment and authors nothing."""

    if not isinstance(target, Mapping) or not all(isinstance(target.get(k), str)
                                                   for k in ("transformation", "base", "candidate")):
        return False
    adopts = target.get("adopts") or []
    if not isinstance(adopts, list) or not all(ADOPT_ELEMENT(a) for a in adopts):
        return False
    try:
        return transformation_id(target["base"], target["candidate"], adopts) == target["transformation"]
    except ValueError:  # a value no record can hold has no identity
        return False


def with_id(record: Mapping[str, Any]) -> dict[str, Any]:
    out = {k: v for k, v in record.items() if k != "id"}
    out["id"] = record_id(out)
    return out


def record_violations(record: Any, *, schema: int | None = None) -> list[str]:
    """Closed record grammar, optionally bound to a caller-selected reader.

    With no reader this is a shape check for either supported wire grammar;
    it grants no version activation. Schema 1 preserves its original equality.
    """

    if not isinstance(record, dict):
        return ["a record is an object"]
    problems = []
    missing = set(_ENVELOPE_REQUIRED) - set(record)
    unknown = set(record) - set(_ENVELOPE_REQUIRED)
    if missing:
        problems.append(f"missing fields {sorted(missing)}")
    if unknown:
        problems.append(f"unknown fields {sorted(unknown)}")
    for name, check in _ENVELOPE_REQUIRED.items():
        if name == "schema":
            if name not in record:
                continue
            value = record.get(name)
            valid = value == 1 if schema == 1 else type(value) is int and value == 2 if schema == 2 \
                else value == 1 or type(value) is int and value == 2
            if not valid:
                problems.append("field schema outside its grammar")
            continue
        if name in record and not check(record[name]):
            problems.append(f"field {name} outside its grammar")
    if problems:
        return problems
    spec = KINDS[record["kind"]]
    if not any(TARGET_TYPES[t](record["target"]) for t in spec.targets):
        problems.append(f"target outside the {record['kind']} target types {list(spec.targets)}")
    if spec.outcomes is None and record["outcome"] is not None:
        problems.append(f"{record['kind']} has no outcome")
    if spec.outcomes is not None and record["outcome"] not in spec.outcomes:
        problems.append(f"outcome outside {sorted(spec.outcomes)}")
    fields = record["fields"]
    if record["kind"] in REPORT_REASONS and set(record["reason"]) - REPORT_REASONS[record["kind"]]:
        problems.append(f"reason outside the {record['kind']} vocabulary")
    if record["kind"] == "FINDING" and fields.get("blocking") is True:
        problems.append("FINDING cannot block")
    if isinstance(record["provenance"], dict) and "approval" in record["provenance"] and spec.tier != "lifecycle":
        problems.append("only a lifecycle record carries a human approval in its provenance")  # F125
    problems += _offer_provenance_problems(record)
    if set(fields) - set(spec.fields):
        problems.append(f"unknown kind fields {sorted(set(fields) - set(spec.fields))}")
    if spec.required - set(fields):
        problems.append(f"missing kind fields {sorted(spec.required - set(fields))}")
    for name, check in spec.fields.items():
        if record["kind"] == "TASK_RESULT" and name == "slots" and record["schema"] == 2:
            check = lambda v: isinstance(v, dict) and all(
                missing_records_value_ok(x) if k == "missing_records" else slot_value_ok(k, x)
                for k, x in v.items())
        if name in fields and not check(fields[name]):
            problems.append(f"kind field {name} outside its grammar")
    if not all(_basis_entry_ok(e) for e in record["basis"]):
        problems.append("a basis entry is outside its grammar")
    elif record["kind"].startswith("INTAKE_") and any(e["mode"] == "execution" for e in record["basis"]):
        # the execution mode is a realization's recorded execution basis (catalogue §4.1), which an intake record
        # has none of: its one object-typed exposure closed by refusal (D-C7-OBJECTS; Phase G plan GR15)
        problems.append("an intake record carries no execution basis")
    elif record["kind"] == "RECONSTRUCTION_PROPOSAL" and any(e["mode"] == "execution" for e in record["basis"]):
        problems.append("a reconstruction proposal carries no execution basis")  # the same closure (plan §3.6 6a)
    elif record["kind"] == "EXTERNAL_ACCEPTANCE" and any(e["mode"] == "execution" for e in record["basis"]):
        problems.append("an import carries no execution basis")  # the same closure (plan §3.7 8b)
    elif record["kind"] == "TASK_RESULT" and any(e["mode"] == "execution" for e in record["basis"]):
        problems.append("a task result carries no execution basis")  # the same closure (gate-lift plan §4.1 L1a, B3)
    elif (record["kind"] == "CHECK_EXECUTION" or record["kind"] == "REVIEW" and isinstance(record["target"], dict)
          and "transformation" in record["target"]) and any(e["mode"] == "execution" for e in record["basis"]):
        problems.append("only a realization's execution part carries an execution basis")  # catalogue §4.1 (R21)
    elif spec.tier == "lifecycle" and any(e["mode"] == "execution" for e in record["basis"]):
        # catalogue §4.1 confines the mode to a realization's execution part: every lifecycle kind, the 6b subject
        # form included (gate-lift plan R157, B3; GR15's, R21's and L1a's B3 precedent)
        problems.append("a lifecycle record carries no execution basis")
    if record["kind"] == "EXTERNAL_CONSULTATION":  # fields by outcome (plan §3.7 8b; review of revision 52, B5)
        if record["basis"]:
            problems.append("a consultation carries no basis")  # an observation of another ledger (8b, N7)
        if record["outcome"] in ("ACCEPTED", "NOT_ACCEPTED"):
            if "head" not in fields or record["outcome"] == "ACCEPTED" and "of" not in fields:
                problems.append("a consultation of a qualified head names it, and an ACCEPTED one the triple read")
        elif "head" in fields or "of" in fields:
            problems.append("only a consultation of a qualified head names a head or a triple read")
    if record["kind"] == "INTAKE_DISPOSITION" and ((not fields.get("paths")) if record["outcome"] == "QUARANTINE"
                                                   else "paths" in fields):
        # a QUARANTINE names observed paths; no other outcome gives them a meaning (Phase G plan GR24)
        problems.append("a QUARANTINE names paths, and no other disposition does")
    if record["kind"] == "REVIEW" and "memory_uncertainty" in fields and record["outcome"] != "PASS":
        problems.append("only a passing review records a memory uncertainty")  # SD-146
    if record["kind"] == "REVIEW" and "offer_acceptance" in fields and (
            record["outcome"] != "PASS" or not TARGET_TYPES["transformation"](record["target"])):
        # R154: confined, so the member never rides on a triple review, an F1 boundary kind that F1 checks by kind
        problems.append("only a passing review of a transformation records an offer acceptance")
    if record["kind"] == "RECONSTRUCTION_PROPOSAL":
        problems += _status_problems(record)
    if record["kind"] == "MODE_TRANSITION":
        problems += _mode_transition_form_problems(fields)
    if record["kind"] == "EXTERNAL_CONSULTATION":
        problems += _consultation_problems(record)
    if record["kind"] == "GATE_DECISION" and record["outcome"] == "ACCEPT" and fields.get("adequacy") != "ADEQUATE":
        problems.append("a gate ACCEPT requires adequacy ADEQUATE")
    try:
        if record_id(record) != record["id"]:
            problems.append("id is not the digest of the record")
    except ValueError as exc:
        problems.append(f"not canonical JSON: {exc}")
    return problems


def _offer_provenance_problems(record: Mapping[str, Any]) -> list[str]:
    """R151's per-kind clause, as F125's ``approval`` rule is one (``_PROVENANCE_MEMBERS`` is shared by every kind): on
    an ``INTAKE_OFFER`` exactly one of ``task`` and ``locator``, matching the producer, the Dispatcher's (``MACHINERY``)
    with its task, a human's with its locator, and never an agent's; on every other kind neither."""

    provenance = record["provenance"] if isinstance(record["provenance"], dict) else {}
    held = {m for m in ("task", "locator") if m in provenance}
    if record["kind"] != "INTAKE_OFFER":
        return ["only an INTAKE_OFFER carries a task or a locator in its provenance"] if held else []
    expected = {"MACHINERY": {"task"}, "HUMAN": {"locator"}}.get(record["actor_class"])
    if expected is None:
        return ["an INTAKE_OFFER is a human's or the Dispatcher's (S-4; A11 §4.4)"]
    if held != expected:
        return [f"a {record['actor_class']} INTAKE_OFFER carries exactly its {sorted(expected)[0]} in its provenance"]
    return []


def _status_problems(record: Mapping[str, Any]) -> list[str]:
    """R155: ``status`` is required on a triple and refused on units; a triple's outcome is ``PROPOSED`` only."""

    triple = TRIPLE(record["target"])
    if triple != ("status" in record["fields"]):
        return ["a reconstruction status is recorded on the subject triple, and only there"]
    if triple and record["outcome"] != "PROPOSED":
        return ["a reconstruction status record proposes: its outcome is PROPOSED"]
    return []


def _mode_transition_form_problems(fields: Mapping[str, Any]) -> list[str]:
    """R157/7a-R2: exactly one closed form. The old unit form's ``from`` and ``to`` differ, and neither is
    ``NATIVE`` until L9's cutover (its quiescence list and resumed baseline belong there)."""

    if set(fields) == {"subject", "mode"} or is_subject_cutover(fields) or is_unit_cutover(fields):
        return []
    if is_rollback(fields):
        # 7b-iii-R1: persistable only from NATIVE to LEGACY; refusal envelopes never become valid records
        if not (isinstance(fields["from"], dict) and fields["from"].get("mode") == "NATIVE"
                and isinstance(fields["to"], dict) and fields["to"].get("mode") == "LEGACY"):
            return ["a rollback MODE_TRANSITION goes from NATIVE to LEGACY"]
        return []
    if set(fields) != {"unit", "from", "to"}:
        return ["a MODE_TRANSITION is {subject, mode}, {unit, from, to}, {subject|unit, from, to, quiescence} or "
                "{subject|unit, from, to, baseline}, exactly one form"]
    problems = []
    if fields["from"] == fields["to"]:
        problems.append("a unit MODE_TRANSITION changes the mode: from and to differ")
    if any(isinstance(fields[k], dict) and fields[k].get("mode") == "NATIVE" for k in ("from", "to")):
        problems.append("a unit MODE_TRANSITION to or from NATIVE waits for the cutover (L9)")
    return problems


def _consultation_problems(record: Mapping[str, Any]) -> list[str]:
    """R159 as confirmed (SD-187), required since L8g (gate-lift plan R170): ``repository`` on every ACCEPTED and
    NOT_ACCEPTED and on no other consultation; exactly one closed reason on a NOT_ACCEPTED without ``of``, and none on
    every other consultation; ``newer`` only on ACCEPTED, a triple of ``of``'s subject other than ``of``."""

    fields, outcome, reasons = record["fields"], record["outcome"], record["reason"]
    problems = []
    reading = outcome in ("ACCEPTED", "NOT_ACCEPTED")
    if "repository" in fields and not reading:
        problems.append("only a consultation of a qualified head names the repository read")
    if reading and "repository" not in fields:
        problems.append("a consultation of a qualified head names the repository it read (L8g)")
    if outcome == "NOT_ACCEPTED" and "of" not in fields and not reasons:
        problems.append("a NOT_ACCEPTED naming no triple carries its one reason (L8g)")
    if reasons and not (outcome == "NOT_ACCEPTED" and "of" not in fields and len(reasons) == 1
                        and reasons[0] in CONSULTATION_REASONS):
        problems.append(f"a consultation's reason is one of {sorted(CONSULTATION_REASONS)}, alone, on a "
                        f"NOT_ACCEPTED naming no triple")
    if "newer" in fields:
        of, newer = fields.get("of"), fields["newer"]
        if outcome != "ACCEPTED" or not isinstance(of, dict) or not isinstance(newer, dict) or newer == of \
                or newer.get("subject") != of.get("subject"):
            problems.append("only an ACCEPTED consultation names a newer triple, of its subject and not the one read")
    return problems


def tier(kind: str) -> str:
    return KINDS[kind].tier


DELTA = shape({"key": list_of(is_token), "value": lambda v: True, "source": one_of("AUTHORED", "ADOPTED")})
_ADMISSION_SECTION = shape(
    {"request_id": is_digest, "decision": one_of("ACCEPT", "REJECT"), "reasons": list_of(is_token),
     "base_commit": is_commit, "admitted_commit": is_commit, "adopted_deltas": list_of(DELTA),
     "integrates": optional(is_digest),
     "refused": list_of(shape({"record_id": is_digest, "reasons": list_of(is_token)}, {"object": is_digest}))}
)
_ABSORPTION_SECTION = shape({"fence": optional(shape({"base": is_commit, "fence_commit": is_commit}))})


def newer_version(entry: Mapping[str, Any]) -> bool:
    """Whether ``entry`` is of a schema version above the highest this SSDS reads, whatever members it has (§3.6)."""

    return type(entry.get("schema")) is int and entry["schema"] > max(READABLE_SCHEMAS)


def entry_violations(entry: Any, active: int | None = None) -> list[str]:
    """Violations of the entry shape of §21.2 (records are checked separately), or ``UNREADABLE_SCHEMA`` alone for an
    entry of a version that is not read (Phase H HR27), one of schema 2 while schema 1 is ``active`` included. A newer
    version is told before the members are compared, any other after it."""

    if not isinstance(entry, dict):
        return ["an entry is an object"]
    if newer_version(entry):
        return ["UNREADABLE_SCHEMA"]
    required = {"ledger_id", "position", "schema", "prev", "entry_kind", "host_key_id", "incarnation_id", "obs",
                "admission", "absorption", "lifecycle", "records"}
    problems = []
    if set(entry) != required:
        problems.append(f"entry fields must be exactly {sorted(required)}")
        return problems
    if isinstance(entry["schema"], (float, list, dict)):
        problems.append("schema outside its grammar")
        return problems
    if entry["schema"] not in READABLE_SCHEMAS or active == 1 and entry["schema"] == 2:
        problems.append("UNREADABLE_SCHEMA")
        return problems
    if not is_unit(entry["ledger_id"]) or not is_int(entry["position"]):
        problems.append("ledger_id or position outside its grammar")
    if entry["position"] == 0 and entry["prev"] is not None:
        problems.append("genesis has no prev")
    if is_int(entry["position"]) and entry["position"] > 0 and not is_digest(entry["prev"]):
        problems.append("prev is the previous entry digest")
    if not one_of(*ENTRY_KINDS)(entry["entry_kind"]):
        problems.append("entry_kind outside its grammar")
    if not is_token(entry["host_key_id"]) or not is_token(entry["incarnation_id"]):
        problems.append("host key or incarnation outside its grammar")
    if not (entry["obs"] is None or is_commit(entry["obs"])):
        problems.append("obs is a commit or null")
    kind = entry["entry_kind"]
    if kind == "ADMISSION" and not (_ADMISSION_SECTION(entry["admission"]) and entry["absorption"] is None and entry["lifecycle"] is None):
        problems.append("an admission entry carries exactly its admission section")
    if kind == "ABSORPTION" and not (_ABSORPTION_SECTION(entry["absorption"]) and entry["admission"] is None
                                     and entry["lifecycle"] is None and entry["records"] == []):
        problems.append("an absorption entry carries its absorption section and no submitted records")
    if kind == "LIFECYCLE":
        lifecycle = entry["lifecycle"]
        if not (isinstance(lifecycle, dict) and one_of(*LIFECYCLE_TIER)(lifecycle.get("kind")) and entry["admission"] is None
                and entry["absorption"] is None):
            problems.append("a lifecycle entry carries one lifecycle record")
        elif entry["obs"] is None and lifecycle.get("kind") not in RECOVERY_LIFECYCLE | {"GENESIS"}:
            problems.append("obs is null only for recovery lifecycle entries")
        if entry["position"] == 0 and isinstance(lifecycle, dict) and lifecycle.get("kind") != "GENESIS":
            problems.append("position 0 is GENESIS")
    if entry["position"] == 0 and kind != "LIFECYCLE":
        problems.append("position 0 is GENESIS")
    if not isinstance(entry["records"], list):
        problems.append("records is a list")
    return problems


def missing_question(value: Any) -> bool:
    """Closed retained A14 question content; parsing grants no authority."""
    return shape({'kind': one_of('MISSING_RECORD_QUESTION'),
                  'version': lambda v: type(v) is int and v == 1,
                  'target': TRIPLE,
                  'gaps': lambda v: _unique_typed(v, gap_ref, nonempty=True)})(value)


def missing_disposition(value: Any) -> bool:
    """Closed retained A14 answer content, with local resolution identities."""
    return shape({'kind': one_of('MISSING_RECORD_DISPOSITION'),
                  'version': lambda v: type(v) is int and v == 1,
                  'target': TRIPLE,
                  'resolutions': lambda v: _unique_typed(v, missing_resolution, nonempty=True)})(value) \
        and len({r['id'] for r in value['resolutions']}) == len(value['resolutions'])


def source_links(record: Mapping[str, Any], objects: Mapping[str, bytes] | None = None) -> tuple[list[dict], list[dict]]:
    """S0 typed source and content edges of a schema-valid record (A14).

    This is grammar-directed discovery, not a scan for digest-shaped strings.
    Content of retained objects is inert; only a recognized typed object can
    supply further semantic edges in the S3 consumer.
    """
    retained = objects or {}
    sources, objects = [], list(record.get('refs') or [])
    target, fields = record.get('target') or {}, record.get('fields') or {}
    kind = record['kind']
    for key in ('record', 'realization', 'offer', 'loss'):
        if key in target:
            sources.append({'record': target[key]})
    if 'records' in target and kind != 'COORDINATION_DECISION':
        sources.extend({'record': rid} for rid in target['records'])
    for key in ('task', 'obligation'):
        if key in target:
            sources.append({key: target[key]})
    for basis in record.get('basis') or []:
        if not isinstance(basis.get('target'), Mapping):
            continue
        for key in ('record', 'task', 'obligation'):
            if key in basis['target']:
                sources.append({key: basis['target'][key]})
    sources.extend({'record': rid} for rid in record.get('supersedes') or [])
    if kind == 'GATE_DECISION':
        objects.append({'store': 'LEDGER', 'digest': target['core'], 'media_type': 'application/json'})
        sources.extend({'record': rid} for rid in fields.get('qualifying') or [])
    if kind == 'REALIZATION' and fields.get('evaluated'):
        objects.append({'store': 'LEDGER', 'digest': fields['evaluated'], 'media_type': 'application/json'})
    if kind == 'EVIDENCE_ASSESSMENT':
        for row in fields.get('observations') or []:
            sources.extend({'record': row[key]} for key in ('observation', 'assessment') if is_digest(row.get(key)))
            if is_digest(row.get('reference')):
                objects.append({'store': 'LEDGER', 'digest': row['reference'], 'media_type': 'application/json'})
    if kind == 'HUMAN_DECISION' and fields.get('content_ref'):
        objects.append({'store': 'LEDGER', 'digest': fields['content_ref']['digest'], 'media_type': 'application/json'})
    if kind == 'TASK_RESULT':
        # Slots are closed typed grammars. Do not walk arbitrary observation,
        # execution, configuration, provenance or retained narrative objects.
        def content(value):
            if CONTENT_REF(value):
                objects.append(value)
            elif isinstance(value, dict):
                for item in value.values():
                    content(item)
            elif isinstance(value, list):
                for item in value:
                    content(item)
        slots = fields.get('slots') or {}
        content(slots)
        for claim in slots.get('claims', ()) if isinstance(slots.get('claims'), list) else ():
            sources.extend({'record': r} for r in claim.get('records', ()))
        for slot in ('findings', 'delegate_returns'):
            for finding in slots.get(slot, ()) if isinstance(slots.get(slot), list) else ():
                if finding.get('of'):
                    sources.append({'record': finding['of']})
        value = (fields.get('slots') or {}).get('missing_records')
        if record['schema'] == 2 and missing_inventory(value):
            sources.extend(value['coverage']['examined'])
            for gap in value['entries']:
                missing = gap['missing']
                sources.append({'record': missing['record']} if 'record' in missing else missing['expected']['anchor'])
                if gap['continuation']:
                    sources.append({'record': gap['continuation']})
            for resolution in value['resolutions']:
                sources.append({'record': resolution['gap']['result']})
                sources.extend({'record': rid} for rid in resolution['evidence'])
                sources.extend({'record': ref.get('result', ref.get('answer'))} for ref in resolution['replaces'])
    # Only the actual question/answer fields activate their retained contracts.
    # An identically tagged object in a narrative slot remains opaque data.
    def read(digest):
        try:
            return json.loads(retained[digest])
        except (KeyError, TypeError, ValueError, UnicodeError, RecursionError):
            return None
    if kind == 'HUMAN_QUESTION':
        for ref in record.get('refs') or []:
            value = read(ref['digest'])
            if missing_question(value):
                sources.extend({'record': gap['result']} for gap in value['gaps'])
    if kind == 'HUMAN_DECISION' and fields.get('content_ref'):
        value = read(fields['content_ref']['digest'])
        if missing_disposition(value):
            for resolution in value['resolutions']:
                sources.append({'record': resolution['gap']['result']})
                sources.extend({'record': rid} for rid in resolution['evidence'])
                sources.extend({'record': ref.get('result', ref.get('answer'))} for ref in resolution['replaces'])
                objects.append(resolution['reason'])
    return sources, objects
