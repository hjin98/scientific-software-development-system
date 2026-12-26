"""One derivation state: S0 record facts and S1 (catalogue §5.2-§5.4).

A :class:`State` is the admitted state ``D_n`` at a position, or a frame
``D_n[X]`` (§7). It holds the S0 facts that every later stratum reads: which
records act, supersession, target conditions, authorship of content, and the
policy in force; and S1, the challenge tier, computed by recursion on strictly
earlier targets.
"""

from __future__ import annotations

import hashlib
import math
import json
import tomllib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from functools import cached_property, lru_cache
from typing import Any

from ssds import analyzers
from ssds.content import GOVERNED_KEY, ID_RE, Structure, TreeView, jcs, scope_identity
from ssds.ledger.read import CUTOVER_RULESET, ACTOR_CLASSES, ACTOR_RE, PEM_TRIGGERS, is_token, submits, record_id

from .history import History, RecordFact, manifest_decl
from .s0 import StructureFacts, tenure_start

F, P, T = 0, 1, 2
UNKNOWN = "UNKNOWN"  # authorship with no admitted producing record (catalogue §5.10 (a))

#: Kinds whose acceptance counts in ACC(s), per governance mode (catalogue §5.5, §19.2).
ACCEPTANCE_KINDS = {"NATIVE": ("ACCEPTANCE",), "LEGACY": ("LEGACY_ACCEPTANCE",), "UNGOVERNED": ()}
#: System floors: kinds that need an authenticated human, whatever policy says (catalogue §3.5).
HUMAN_FLOOR = frozenset({"GATE_DECISION", "RISK_OVERRIDE", "CONTINUITY_ATTESTATION", "PRODUCT_SCOPE_ACCEPTANCE",
                         "HUMAN_DECISION", "LINEAGE_ATTESTATION", "NON_AUTHORSHIP_ATTESTATION",
                         "EXTERNAL_ACCEPTANCE"})  # the import: a human's only (Phase G plan GR36)
def analyzer_set_digest(identities: Iterable[str]) -> str:
    """The digest a genesis records for its analyzer list: ``sha256`` of the list's JCS form (``admission.genesis``)."""

    return "sha256:" + hashlib.sha256(jcs(list(identities))).hexdigest()


#: C3 (SD-149): a genesis analyzer digest -> the system set it pins, for every set a system version has pinned.
KNOWN_ANALYZER_SETS = {analyzer_set_digest(ids): frozenset(ids) for ids in analyzers.SYSTEM_SETS}


def record_ruleset(ruleset: Mapping[str, Any]) -> dict[str, Any]:
    """A record citation pins the analyzer digest, even when History selects an adopted list."""

    citation = {k: ruleset[k] for k in ("system", "policy", "analyzers")}
    pinned = citation["analyzers"]
    if isinstance(pinned, list):
        identity = next((d for d, members in KNOWN_ANALYZER_SETS.items()
                         if members == frozenset(pinned) and len(members) == len(pinned)), None)
        if identity is None:
            raise ValueError("unknown adopted analyzer set")
        citation["analyzers"] = identity
    return citation


#: Kinds only machinery produces (catalogue §3.4 "produced by machinery", §17.5; Phase F reading F98).
MACHINERY_FLOOR = frozenset({"REALIZATION", "CHECK_EXECUTION", "CUSTODY_ENUMERATION", "EXTERNAL_CONSULTATION"})


def triple_key(subject: str, scope_id: str, rev: str) -> str:
    return f"triple:{subject}:{scope_id}:{rev}"


def a19(state: Any) -> bool:
    """Amendment A19 (SD-297) is in force in ``state``: activated schema 2 on ``ssds-rules/4``, the system in force at
    the state's position. Frozen ``/1``-``/3`` and schema 1 keep their meaning (A19: only the under-development
    schema-2 ``ssds-rules/4`` route changes)."""

    return state.h.ruleset(state.n)["system"] == CUTOVER_RULESET and state.h.schema(state.n) == 2


def target_key(target: Any) -> str | None:
    """The key a challenge-tier record targets: a record id or a subject triple."""

    if isinstance(target, dict):
        if "record" in target:
            return target["record"]
        if {"subject", "scope_id", "rev"} <= set(target):
            return triple_key(target["subject"], target["scope_id"], target["rev"])
    return None



#: The kinds of designated runner (catalogue §17.5): one the Dispatcher runs, or an external custody runner.
RUNNER_CLASS_KINDS = frozenset({"DISPATCHER", "EXTERNAL_CUSTODY"})



def policy_at(history: Any, position: int) -> "Policy | None":
    """The policy in force at ``position``, parsed once per pinned system and digest; None when the stored
    policy is one this parser refuses (a later tightening), which every reader treats on its safe side."""

    ruleset = history.ruleset(position)
    digest, system = ruleset["policy"], ruleset["system"]
    key = (system, digest)
    cache = history.__dict__.setdefault("_policies", {})
    if key not in cache:
        try:
            cache[key] = Policy.parse(history.objects.get(digest), system=system)
        except ValueError:
            cache[key] = None
    return cache[key]

@dataclass(frozen=True)
class ForeignChange:
    """An intake object of the second kind (catalogue §18.4; Phase G plan reading GR14): an ``ABSORPTION`` entry
    whose observed head moves the observed tree, identified by that entry's digest as a ``delta`` target is. Its
    ``paths`` are those it changed or added; ``removed`` those it removed, kept apart because a ``QUARANTINE``
    names observed paths only. ``base`` is the view they are read against (gate-lift plan R139), the one base every
    reader of the change shares (the advisory classifier query in ``queries.py``, which no stratum consumes, and its
    rename evidence); it is not part of the change's identity."""

    absorption: str
    position: int
    paths: tuple[str, ...]
    removed: tuple[str, ...]
    base: TreeView = field(compare=False, repr=False)


@dataclass(frozen=True)
class RunnerClass:
    """A designated runner class (catalogue §17.5; Phase F step 9a, reading F76): its kind, the runner keys it
    designates (trust roots, §25.2), the execution attributes it records, and whether it observes every read outside
    the realization's tree (the read-observation flag)."""

    kind: str
    keys: tuple[str, ...]
    attributes: tuple[str, ...]
    observes_outside_reads: bool
    bound_seconds: float | None = None  # R68: absent classes cannot run checks


def _runners(raw: Any) -> dict[str, RunnerClass]:
    """``[runners.<class>]``: each designated class, closed."""

    if not isinstance(raw, dict):
        raise ValueError("[runners] is a table of runner classes")
    out: dict[str, RunnerClass] = {}
    for name, table in raw.items():
        required = {"kind", "keys", "attributes", "observes_outside_reads"}
        if not isinstance(table, dict) or not required <= set(table) <= required | {"bound_seconds"}:
            raise ValueError(f"[runners.{name}] has kind, keys, attributes, observes_outside_reads "
                             "and optional bound_seconds")
        keys, attributes = table["keys"], table["attributes"]
        if table["kind"] not in RUNNER_CLASS_KINDS:
            raise ValueError(f"[runners.{name}] kind is one of {sorted(RUNNER_CLASS_KINDS)}")
        if not isinstance(keys, list) or not keys or not all(isinstance(k, str) and k for k in keys) \
                or len(set(keys)) != len(keys):
            raise ValueError(f"[runners.{name}] keys is a non-empty list of distinct runner key ids")
        if not isinstance(attributes, list) or not all(isinstance(a, str) and a for a in attributes) \
                or len(set(attributes)) != len(attributes):
            raise ValueError(f"[runners.{name}] attributes is a list of distinct attribute names")
        if not isinstance(table["observes_outside_reads"], bool):
            raise ValueError(f"[runners.{name}] observes_outside_reads is a boolean")
        bound = table.get("bound_seconds")
        if "bound_seconds" in table and (isinstance(bound, bool) or not isinstance(bound, (int, float))
                                        or not math.isfinite(bound) or bound <= 0):
            raise ValueError(f"[runners.{name}] bound_seconds is finite and positive")
        out[name] = RunnerClass(table["kind"], tuple(keys), tuple(attributes), table["observes_outside_reads"], bound)
    return out


#: The default cap on a brief's tag-matched memory entries (S-10 item 6), which ``[pem] match_cap`` replaces.
PEM_MATCH_CAP = 10

# Manual §19.3, SD-228: ordered statuses and policy defaults (not floors).
RECONSTRUCTION_STATUSES = ("OPAQUE", "PARTIAL", "RECONSTRUCTED")
RECONSTRUCTION_MINIMUM = {"D1": "RECONSTRUCTED", "D2": "RECONSTRUCTED",
                          "D3": "RECONSTRUCTED", "D4": "PARTIAL"}


def _refused(error: Exception, *_args: Any, **_kwargs: Any) -> None:
    """A policy that cannot be read is a ``ValueError``, which every caller handles. A ``TypeError`` keeps its text,
    which :func:`policy_refusal_detail` shows for refusals already retained; any other failure is named by its type."""

    if isinstance(error, ValueError):
        raise error
    raise ValueError(str(error) if isinstance(error, TypeError) else type(error).__name__) from None


@analyzers.total(_refused)
def _policy_toml(data: bytes) -> dict[str, Any]:
    return tomllib.loads(data.decode("utf-8"))


@dataclass(frozen=True)
class Policy:
    """Project policy parameters (catalogue §25.3; closed schema 1).

    ``[domains.<D>]`` holds the per-domain table of Phase D reading 2. ``[workflow]`` holds the keys the
    Manual leaves to project policy for the workflow layer (Phase E reading E10); an absent key takes the
    system default, and a value weaker than its system floor is a static error.
    """

    domains: dict[str, dict[str, Any]]
    workflow: dict[str, Any] = field(default_factory=dict)
    runners: dict[str, RunnerClass] = field(default_factory=dict)  # ``[runners.<class>]``: designated classes (§17.5)
    #: ``[pem_root]`` (Manual §5.1; S-10 item 1; SD-146): ``{subject, root, partitions}``, or None when absent, whose
    #: default reading (R2, Manual §16.11 (a)) is L2's to build.
    pem_root: dict[str, Any] | None = None
    match_cap: int = PEM_MATCH_CAP  # ``[pem] match_cap`` (S-10 item 6; SD-146)
    #: ``[pem] acceptors`` (C1, SD-147): the actors, or ``class:<c>``, whose acceptance of the PEM subject names a
    #: publication (§3.5's form); empty when absent, so no publication counts.
    pem_acceptors: tuple[str, ...] = ()
    pem_mature: tuple[str, ...] = ()  # ``[pem] mature`` (C1): the units policy tags ``mature`` (§16.11 (b))
    pem_triggers: tuple[str, ...] = ()  # ``[pem] triggers`` (C1): closed to ``tag_match``
    #: ``[publication] takeover_wait_seconds`` (SD-169; gate-lift plan R103): §22.3's takeover wait, finite and positive
    takeover_wait_seconds: float = 300.0
    #: ``[identity] designated`` (S-6; gate-lift plan R158): the humans who designate repository identities, or None
    #: when absent, A11's default (any authenticated human under the trust roots in force); read by L8g.
    identity_designated: tuple[str, ...] | None = None
    #: ``[external] reconsult_after`` (S-7; R159): an integer of at least 1, or None when absent; read by L8h.
    reconsult_after: int | None = None
    #: One human release owner for each exactly designated legacy protocol (SD-194).
    legacy_owners: dict[str, str] = field(default_factory=dict)

    @classmethod
    @analyzers.total(_refused)
    def parse(cls, data: bytes | None, *, system: str = "ssds-rules/1") -> Policy:
        if not data:
            return cls({})
        raw = tomllib.loads(data.decode("utf-8"))
        if raw.get("schema") != 1 or not set(raw) <= {"schema", "domains", "workflow", "runners", "pem_root", "pem",
                                                      "publication", "identity", "external", "legacy_owners"}:
            raise ValueError("policy schema 1 has only schema, [domains.<D>], [workflow], [runners.<class>], "
                             "[pem_root], [pem], [publication], [identity], [external] and [legacy_owners]")
        # R156: S-5's cutover designation, ``cutover_holders``; its qualification reuses ``acceptors``
        allowed = {"owner", "adjudicators", "acceptors", "required_judgments", "gates", "gate_holders", "evidence",
                   "claim_owner", "humans", "unattested_agents", "cutover_holders", "reconstruction_minimum"}
        if system == CUTOVER_RULESET:
            allowed.add("missing_record_stakeholders")
        domains = raw.get("domains", {})
        if not isinstance(domains, dict):
            raise ValueError("[domains] is a table of domain tables")
        for name, table in domains.items():
            if (system == CUTOVER_RULESET and not isinstance(table, dict)) or not set(table) <= allowed:
                raise ValueError(f"unknown policy key in domain {name}")
            if "missing_record_stakeholders" in table:
                members = table["missing_record_stakeholders"]
                path = f"[domains.{name}].missing_record_stakeholders"
                if not isinstance(members, list):
                    raise ValueError(f"{path} is a list of unique exact human actor ids")
                for index, actor in enumerate(members):
                    if not isinstance(actor, str) or not actor.startswith("human:") \
                            or not ACTOR_RE.fullmatch(actor) or any(c in actor for c in "*?[]"):
                        raise ValueError(f"{path}[{index}] is not an exact human actor id")
                    if actor in members[:index]:
                        raise ValueError(f"{path}[{index}] duplicates an earlier member")
            if "reconstruction_minimum" in table and (not isinstance(table["reconstruction_minimum"], str)
                    or table["reconstruction_minimum"] not in RECONSTRUCTION_STATUSES):
                raise ValueError(f"[domains.{name}] reconstruction_minimum is OPAQUE, PARTIAL or RECONSTRUCTED")
            if "evidence" in table and not isinstance(table["evidence"], bool):
                raise ValueError(f"[domains.{name}] evidence is a boolean: whether its claims require evidence "
                                 f"(§25.3; Phase F reading F87)")
            if "cutover_holders" in table and not _humans(table["cutover_holders"]):
                raise ValueError(f"[domains.{name}] cutover_holders is a non-empty list of human actor ids: the "
                                 f"cutover is human-gated (S-5; gate-lift plan R156)")
        pem = _pem(raw.get("pem", {}))
        return cls(dict(raw.get("domains", {})), _workflow(raw.get("workflow", {})), _runners(raw.get("runners", {})),
                   _pem_root(raw["pem_root"]) if "pem_root" in raw else None, pem["match_cap"], pem["acceptors"],
                   pem["mature"], pem["triggers"], _publication(raw.get("publication", {})),
                   _identity(raw.get("identity", {})), _external(raw.get("external", {})),
                   _legacy_owners(raw.get("legacy_owners", {})))

    def get(self, domain: str | None, key: str, default: Any = ()) -> Any:
        return self.domains.get(domain or "", {}).get(key, default)

    def reconstruction_minimum(self, domain: str | None) -> str | None:
        """SD-228: an explicit minimum replaces the domain default, including OPAQUE."""

        minimum = self.get(domain, "reconstruction_minimum", None)
        return minimum if minimum is not None else RECONSTRUCTION_MINIMUM.get(domain)

    def flow(self, key: str) -> Any:
        """A ``[workflow]`` value, or its system default."""

        return self.workflow.get(key, WORKFLOW_DEFAULTS[key])


def _publication(raw: Any) -> float:
    """``[publication]`` (SD-169; gate-lift plan R103): only ``takeover_wait_seconds``, finite and positive, default
    300 (catalogue §22.3's proposed default)."""

    if not isinstance(raw, dict) or not set(raw) <= {"takeover_wait_seconds"}:
        raise ValueError("[publication] has only takeover_wait_seconds")
    wait = raw.get("takeover_wait_seconds", 300.0)
    if isinstance(wait, bool) or not isinstance(wait, (int, float)) or not math.isfinite(wait) or wait <= 0:
        raise ValueError("[publication] takeover_wait_seconds is finite and positive")
    return float(wait)


def _humans(value: Any, unique: bool = False) -> bool:
    """A non-empty list of human actor ids (§3.5's ``human:`` actors), unique when asked; a present empty list is
    refused, as R9 refuses an empty genesis list."""

    return isinstance(value, list) and bool(value) and all(
        isinstance(v, str) and v.startswith("human:") and bool(ACTOR_RE.fullmatch(v)) for v in value) \
        and (not unique or len(set(value)) == len(value))


def _identity(raw: Any) -> tuple[str, ...] | None:
    """``[identity]`` (S-6; gate-lift plan R158): only ``designated``, a non-empty, unique list of human actor ids; None
    when absent, A11's explicit default (any authenticated human under the trust roots in force)."""

    if not isinstance(raw, dict) or not set(raw) <= {"designated"}:
        raise ValueError("[identity] has only designated")
    if "designated" not in raw:
        return None
    if not _humans(raw["designated"], unique=True):
        raise ValueError("[identity] designated is a non-empty list of unique human actor ids")
    return tuple(raw["designated"])


def _legacy_owners(raw: Any) -> dict[str, str]:
    if not isinstance(raw, dict) or any(not is_token(protocol) or not _humans([actor])
                                       for protocol, actor in raw.items()):
        raise ValueError("[legacy_owners] maps exact legacy protocol tokens to individual human actor IDs")
    return dict(raw)


def _external(raw: Any) -> int | None:
    """``[external]`` (S-7; gate-lift plan R159): only ``reconsult_after``, an integer of at least 1 (0 would make
    ``RECONSULT`` permanently owed), parsed as ``match_cap`` is; None when absent, its meaning L8h's."""

    if not isinstance(raw, dict) or not set(raw) <= {"reconsult_after"}:
        raise ValueError("[external] has only reconsult_after")
    if "reconsult_after" not in raw:
        return None
    after = raw["reconsult_after"]
    if not isinstance(after, int) or isinstance(after, bool) or after < 1:
        raise ValueError("[external] reconsult_after is an integer of at least 1")
    return after


def _pem_root(raw: Any) -> dict[str, Any]:
    """``{subject, root, partitions}``, each a unit id; ``partitions`` a list of unique ids, possibly empty."""

    if not isinstance(raw, dict) or set(raw) != {"subject", "root", "partitions"}:
        raise ValueError("[pem_root] is exactly subject, root and partitions")
    unit = lambda v: isinstance(v, str) and bool(ID_RE.fullmatch(v))  # noqa: E731
    partitions = raw["partitions"]
    if not unit(raw["subject"]) or not unit(raw["root"]) or not isinstance(partitions, list) \
            or not all(unit(p) for p in partitions) or len(set(partitions)) != len(partitions):
        raise ValueError("[pem_root] subject and root are unit ids and partitions a list of unique unit ids")
    return {"subject": raw["subject"], "root": raw["root"], "partitions": tuple(partitions)}


def _pem(raw: Any) -> dict[str, Any]:
    """``[pem]``: ``match_cap`` (SD-146) and C1's ``acceptors``, ``mature`` and ``triggers`` (SD-147), closed."""

    if not isinstance(raw, dict) or not set(raw) <= {"match_cap", "acceptors", "mature", "triggers"}:
        raise ValueError("[pem] has only match_cap, acceptors, mature and triggers")
    cap = raw.get("match_cap", PEM_MATCH_CAP)
    if not isinstance(cap, int) or isinstance(cap, bool) or cap < 1:
        raise ValueError("[pem] match_cap is an integer of at least 1")

    def unique(key: str, ok: Any, what: str, nonempty: bool = False) -> tuple[str, ...]:
        value = raw.get(key, [])
        if key in raw and (not isinstance(value, list) or (nonempty and not value)
                           or not all(isinstance(v, str) and ok(v) for v in value) or len(set(value)) != len(value)):
            raise ValueError(f"[pem] {key} is a {'non-empty ' if nonempty else ''}list of unique {what}")
        return tuple(value)

    return {"match_cap": cap,
            "acceptors": unique("acceptors", _acceptor, "actors or class:<c> (§3.5)", nonempty=True),
            "mature": unique("mature", lambda v: bool(ID_RE.fullmatch(v)), "unit ids"),
            "triggers": unique("triggers", lambda v: v in PEM_TRIGGERS, f"triggers from {sorted(PEM_TRIGGERS)}")}


def _acceptor(value: str) -> bool:
    """§3.5's form, as ``[domains.<D>] acceptors`` uses it: an actor id, or ``class:<c>`` for an actor class."""

    if value.startswith("class:"):
        return value[len("class:"):] in ACTOR_CLASSES
    return bool(value) and not any(c.isspace() for c in value)


#: System budget cap and the default a policy may lower (catalogue §13.7).
BUDGET_CAP = 10
#: Obligation kinds no risk override or policy lets discharge provisionally (§10.5).
NEVER_PROVISIONAL = frozenset({"GATE", "HUMAN_ATTENTION", "ADJUDICATE", "INTEGRITY"})
CONCERNS = frozenset({"security", "storage", "concurrency", "performance", "configuration", "release"})
MATERIALITY = ("ROUTINE", "MATERIAL", "CRITICAL")
ITEM_KINDS = frozenset({"IMPLEMENT", "REPAIR", "MIGRATE", "INVESTIGATE", "AUTHOR", "DOCUMENT"})
WORKFLOW_DEFAULTS: dict[str, Any] = {
    "standing_plan": None,  # §12.5: with none, decisions outside every plan go to the human
    "budget": 3,  # §13.7 [proposed default]
    "provisional_kinds": (),  # §10.3, §10.4: kinds policy lets continue provisionally
    "protected_surfaces": (),  # §25.3: units and paths no agent write scope may hold
    "serialization_surfaces": (),  # §9.2: units at most one mutating task's write scope meets at a time
    "concern_tags": {},  # §16.3: concern -> units whose write-scope intersection injects that owner
    "waive_item_level_review": (),  # §13.7: item kinds whose item-level review policy waives
    "floors": (),  # §15.4: raise-only entries {kind, reason, domain, materiality}
}


def _workflow(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict) or not set(raw) <= set(WORKFLOW_DEFAULTS):
        raise ValueError(f"unknown [workflow] key {sorted(set(raw) - set(WORKFLOW_DEFAULTS)) if isinstance(raw, dict) else raw}")

    def strings(key: str, allowed: frozenset[str] | None = None) -> tuple[str, ...]:
        value = raw[key]
        if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value):
            raise ValueError(f"[workflow] {key} is a list of strings")
        if allowed is not None and not set(value) <= allowed:
            raise ValueError(f"[workflow] {key} outside {sorted(allowed)}")
        return tuple(value)

    out: dict[str, Any] = {}
    if "standing_plan" in raw:
        if not isinstance(raw["standing_plan"], str) or not raw["standing_plan"]:
            raise ValueError("[workflow] standing_plan names a plan subject")
        out["standing_plan"] = raw["standing_plan"]
    if "budget" in raw:
        budget = raw["budget"]
        if not isinstance(budget, int) or isinstance(budget, bool) or not 1 <= budget <= BUDGET_CAP:
            raise ValueError(f"[workflow] budget is an integer from 1 to the system cap {BUDGET_CAP}")
        out["budget"] = budget
    if "provisional_kinds" in raw:
        kinds = strings("provisional_kinds")
        if set(kinds) & NEVER_PROVISIONAL:
            raise ValueError(f"[workflow] provisional_kinds may not name {sorted(NEVER_PROVISIONAL)}")
        out["provisional_kinds"] = kinds
    if "serialization_surfaces" in raw:
        out["serialization_surfaces"] = strings("serialization_surfaces")
    if "protected_surfaces" in raw:
        out["protected_surfaces"] = strings("protected_surfaces")
    if "waive_item_level_review" in raw:
        out["waive_item_level_review"] = strings("waive_item_level_review", ITEM_KINDS)
    if "concern_tags" in raw:
        tags = raw["concern_tags"]
        if not isinstance(tags, dict) or not set(tags) <= CONCERNS:
            raise ValueError(f"[workflow] concern_tags keys are {sorted(CONCERNS)}")
        out["concern_tags"] = {name: tuple(units) for name, units in sorted(tags.items())
                               if isinstance(units, list) and all(isinstance(u, str) for u in units)}
        if len(out["concern_tags"]) != len(tags):
            raise ValueError("[workflow] concern_tags values are lists of units")
    if "floors" in raw:
        floors = []
        for entry in raw["floors"] if isinstance(raw["floors"], list) else [None]:
            if (not isinstance(entry, dict) or not {"kind", "materiality"} <= set(entry)
                    or not set(entry) <= {"kind", "reason", "domain", "materiality"}
                    or entry["materiality"] not in MATERIALITY or not all(isinstance(v, str) for v in entry.values())):
                raise ValueError("[[workflow.floors]] is {kind, materiality[, reason, domain]}, raising only")
            floors.append(dict(sorted(entry.items())))
        out["floors"] = tuple(floors)
    return out


def admission_effect(history: History, position: int) -> tuple[str, str] | None:
    """``(B_n, C_n)`` of an accepted admission with an effect at ``position``, else None: L6's admission-only query,
    which ``fenced_by`` reads to attribute every fence of a chain to the original admission (R77; R104 keeps it)."""

    body = history.chain.entries[position].entry
    admission = body.get("admission") if body.get("entry_kind") == "ADMISSION" else None
    if not admission or admission.get("decision") != "ACCEPT" \
            or admission.get("admitted_commit") == admission.get("base_commit"):
        return None
    return admission["base_commit"], admission["admitted_commit"]


def fenced_by(history: History, k: int) -> int | None:
    """``State.fenced_by``, from the ledger alone and shared by every state of the history (R77)."""

    cache = history.__dict__.setdefault("_fenced_by", {})
    if k in cache:
        return cache[k]
    found = None
    body = history.chain.entries[k].entry
    fence = (body.get("absorption") or {}).get("fence") if body.get("entry_kind") == "ABSORPTION" else None
    if isinstance(fence, dict) and body.get("obs") is not None and body.get("obs") == fence.get("base"):
        base = fence["base"]
        for m in range(k - 1, 0, -1):
            effect = admission_effect(history, m)
            if effect is not None:
                found = m if effect[0] == base else None
                break
            obs = history.chain.entries[m].entry.get("obs")
            if obs is not None and obs != base:
                break  # n is settled before k: k fences nothing
    cache[k] = found
    return found


def publication_effect(history: History, position: int) -> tuple[str, str] | None:
    """``State.publication_effect`` (R104): an admission's ``(B_n, C_n)``, or a fencing absorption ``k``'s
    ``(B_n, F_k)``, where ``B_n`` is its fence section's base, the base of the admission it fences."""

    effect = admission_effect(history, position)
    if effect is not None:
        return effect
    if fenced_by(history, position) is None:
        return None
    fence = history.chain.entries[position].entry["absorption"]["fence"]
    return fence["base"], fence["fence_commit"]


class State:
    """The admitted state at ``position`` (default: the last readable one), or a frame when ``frame`` is given."""

    def __init__(self, history: History, position: int | None = None, frame: Any = None) -> None:
        self.h = history
        self.n = history.last if position is None else position
        if not 0 <= self.n <= history.last:
            raise ValueError("position outside the readable prefix")
        self.frame = frame
        self.view: TreeView = frame.view if frame is not None else history.view(self.n)
        self.s0 = StructureFacts(self.view, manifest_decl(self.view))
        self.records: dict[str, RecordFact] = {
            rid: fact for rid, fact in history.records.items() if fact.position <= self.n
        }

    # -- basic record facts ---------------------------------------------------------------

    def record(self, rid: str) -> dict[str, Any]:
        return self.records[rid].record

    def position_of(self, rid: str) -> int:
        return self.records[rid].position

    @cached_property
    def by_kind(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        for rid, fact in sorted(self.records.items(), key=lambda item: (item[1].position, item[0])):
            out.setdefault(fact.record["kind"], []).append(rid)
        return out

    def of_kind(self, *kinds: str) -> list[str]:
        return [rid for kind in kinds for rid in self.by_kind.get(kind, [])]

    @cached_property
    def targeting(self) -> dict[str, list[str]]:
        """Target key -> challenge-tier records targeting it, in position order."""

        out: dict[str, list[str]] = {}
        for rid in self.of_kind("CHALLENGE", "ADJUDICATION", "WITHDRAWAL", "RISK_OVERRIDE"):
            key = target_key(self.record(rid)["target"])
            if key:
                out.setdefault(key, []).append(rid)
        return out

    @cached_property
    def policy(self) -> Policy:
        ruleset = self.h.ruleset(self.n)
        return Policy.parse(self.h.objects.get(ruleset["policy"]), system=ruleset["system"])

    def mode_spec(self, subject: str) -> Mapping[str, Any]:
        return self.frame.mode_spec(subject) if self.frame is not None else self.h.mode(self.n, subject)

    def mode(self, subject: str) -> str:
        return self.mode_spec(subject).get("mode", "")

    def acceptance_kinds(self, subject: str) -> tuple[str, ...]:
        """The kinds ``ACC(s)`` counts: by mode, except that an ``EXTERNAL`` subject counts its imports alone, in any
        mode but ``UNCLASSIFIED`` (Manual §19.1, §20.2; Phase G plan GR36)."""

        if self.view.structure.kind(subject) == "EXTERNAL":
            return () if self.mode(subject) == "UNCLASSIFIED" else ("EXTERNAL_ACCEPTANCE",)
        return ACCEPTANCE_KINDS.get(self.mode(subject), ())

    # -- enactments and the acting rule (§5.2) ---------------------------------------------

    @cached_property
    def submissions(self) -> dict[str, str]:
        """Transformation id -> the task whose result first submitted it (its enactment)."""

        out: dict[str, str] = {}
        for rid in self.of_kind("TASK_RESULT"):
            target = self.record(rid)["target"]
            if submits(target):
                out.setdefault(target["transformation"], target["task"])
        return out

    def enactment(self, transformation: str) -> str | None:
        """The task whose result first submitted ``X``; a rebase ``X'``'s is ``X``'s (§5.2; L4b)."""

        found = self.submissions.get(transformation)
        if found is None:
            original = self.h.rebased(transformation, self.n)
            found = self.submissions.get(original) if original is not None else None
        return found

    @cached_property
    def integrated(self) -> dict[str, int]:
        """Enactment (task) -> the position at which it integrated, at or before n."""

        out: dict[str, int] = {}
        for position, integration in self.h.integrations.items():
            if position <= self.n and integration.transformation:
                task = self.enactment(integration.transformation)
                if task is not None:
                    out.setdefault(task, position)
        return out

    # -- fences and settlement (catalogue §22.3; integration design I10; gate-lift plan R77, R78) ----------------

    def _admission_effect(self, position: int) -> tuple[str, str] | None:
        """``(B_n, C_n)`` of an accepted admission with an effect at ``position``, else None (L6's attribution,
        unchanged: :func:`admission_effect`)."""

        return admission_effect(self.h, position)

    def fenced_by(self, k: int) -> int | None:
        """The admission absorption ``k`` fences (R77), from the ledger alone: ``obs_k`` is its fence section's
        ``base``, and ``n`` is the latest accepted admission before ``k`` with an effect on that base, when nothing
        strictly between settles ``n`` (a non-null ``obs`` other than ``B_n``) or is another accepted admission with an
        effect. Fences of the same base, refused requests observing ``B_n`` and null-``obs`` recovery entries may lie
        between. Any other fence section fences nothing. Shared by every state of the history (:func:`fenced_by`)."""

        return fenced_by(self.h, k)

    def publication_effect(self, position: int) -> tuple[str, str] | None:
        """The publication effect the publisher acts on (gate-lift plan §4.9, R104; the integration design I9):
        ``(B_n, C_n)`` for an admission with an effect, ``(B_n, F_k)`` for a fencing absorption ``k``, else None."""

        return publication_effect(self.h, position)

    @cached_property
    def fences(self) -> dict[int, tuple[int, ...]]:
        """Admission ``n`` -> its fencing absorptions at or before this state's position, in order."""

        out: dict[int, list[int]] = {}
        for k in range(1, self.n + 1):
            n = self.fenced_by(k)
            if n is not None:
                out.setdefault(n, []).append(k)
        return {n: tuple(ks) for n, ks in out.items()}

    def settled(self, n: int) -> bool:
        """``settled(n)`` at this state's position (R78, §22.3): some admitted entry after ``n``, at or before ``n``
        here, has a non-null ``obs`` other than ``B_n``. A null ``obs`` (a recovery entry) settles nothing."""

        effect = self._admission_effect(n)
        if effect is None:
            return True
        base = effect[0]
        return any((obs := self.h.chain.entries[j].entry.get("obs")) is not None and obs != base
                   for j in range(n + 1, self.n + 1))

    def acts(self, rid: str) -> bool:
        frame = self.record(rid)["frame"]
        if frame == "ADMITTED":
            return True
        task = self.enactment(frame["transformation"])
        if task is not None and task in self.integrated:
            return True
        return self.frame is not None and task is not None and task == self.frame.enactment

    @cached_property
    def supersessions(self) -> dict[str, list[str]]:
        """Record id -> the acting records naming it in ``supersedes``."""

        out: dict[str, list[str]] = {}
        for rid, fact in self.records.items():
            for old in fact.record["supersedes"]:
                if self.acts(rid):
                    out.setdefault(old, []).append(rid)
        return out

    def superseded(self, rid: str) -> bool:
        return bool(self.supersessions.get(rid))

    # -- structure facts in this state -----------------------------------------------------

    def cur(self, unit: str) -> str:
        return self.view.rev(unit)

    def subject_triple(self, subject: str) -> tuple[str, str, str]:
        return subject, self.view.scope_id(subject), self.cur(subject)

    def current_delta(self, key: tuple[str, str]) -> tuple[str, Any] | None:
        """The quarantined delta of ``key`` now (reading F21): the digest of the absorption entry whose observed
        head first showed the key's current observed value, and that value. ``None`` when the key is not
        quarantined, the observed manifest does not parse, or no absorption began the current value's run.
        A function of the ledger alone; an adopting ``ABSORB`` must name exactly this (revision 15)."""

        if self.frame is not None or key not in self.s0.quarantine:
            return None
        observed = manifest_decl(self.view)
        if observed is None:
            return None
        value = observed.get(key)
        p = self.n
        while p > 0:
            before = manifest_decl(self.h.view(p - 1))
            if before is None or before.get(key) != value:
                break  # an unparsed manifest ends the run as a different value does (review 193b654 N1)
            p -= 1
        entry = self.h.chain.entries[p]
        if entry.entry.get("entry_kind") != "ABSORPTION":
            return None
        return entry.digest, value

    def delta_began(self, absorption: str, key: tuple[str, str]) -> bool:
        """``(absorption, key)`` names a delta at some position through ``n`` (reading F21; Phase G plan §3.1
        2c): ``absorption`` is an ``ABSORPTION`` entry at whose position the key's observed value differs from
        ``Σ`` there and from the previous position's, an unparsed previous manifest ending a run as a different
        value does. Currency is not required: a classification of an earlier run's delta is advisory."""

        for p in range(1, self.n + 1):
            entry = self.h.chain.entries[p]
            if entry.digest != absorption:
                continue
            observed = manifest_decl(self.h.view(p)) if entry.entry.get("entry_kind") == "ABSORPTION" else None
            if observed is None or observed.get(key) == self.h.sigma(p).get(key):
                return False
            before = manifest_decl(self.h.view(p - 1))
            return before is None or before.get(key) != observed.get(key)
        return False

    def delta_paths(self, absorption: str, key: tuple[str, str]) -> frozenset[str]:
        """The observed paths a ``QUARANTINE`` of the delta ``(absorption, key)`` may name (catalogue §18.4; reading
        GR24), empty when ``absorption`` begins no delta of ``key``. At the delta's position ``p``, both sides read
        ``T_p``, under ``Σ_p`` and under ``Σ_p`` with the observed value: for the governed key, the paths whose
        governed status differs; otherwise the files the unit's scope terms resolve to on either side."""

        if not self.delta_began(absorption, key):
            return frozenset()
        p = next(p for p in range(1, self.n + 1) if self.h.chain.entries[p].digest == absorption)
        before = self.h.view(p)
        observed = manifest_decl(before)
        assert observed is not None  # delta_began read it
        after = TreeView(before.tree, before.structure.override(key, observed.get(key)), before.manifest_path)
        if key == GOVERNED_KEY:
            return frozenset(path for path in before.tree if before.governed(path) != after.governed(path))
        return frozenset(span.path for view in (before, after) for region in view.term_resolutions.get(key[0], ())
                         if region is not None for span in region)

    @cached_property
    def foreign_changes(self) -> tuple[ForeignChange, ...]:
        """Every foreign change through ``n``, oldest first (Manual §18.1: content not produced by an admitted
        request; reading GR14). A function of the ledger and its trees alone. None is derived from an absorption
        that leaves the tree as it was, from a fencing absorption (it observes the published head ``B_n``, SSDS's
        own content, catalogue §22.3), or from paths admitted structure declares ungoverned (§18.2 maps changed
        paths to effective leaves). The diff base is "the last admitted observed tree" (§18.2), read by
        :meth:`foreign_base` (gate-lift plan R139)."""

        cache = self.h.__dict__.setdefault("_foreign_changes", {})  # per position, shared by every state of h
        for p in range(1, self.n + 1):
            if p not in cache:
                cache[p] = self._foreign_change(p)
        return tuple(cache[p] for p in range(1, self.n + 1) if cache[p] is not None)

    def _foreign_change(self, p: int) -> ForeignChange | None:
        entry = self.h.chain.entries[p]
        if entry.entry.get("entry_kind") != "ABSORPTION" or entry.entry["absorption"].get("fence") is not None \
                or self.h.head(p) == self.h.head(p - 1):
            return None
        before, after = self.foreign_base(p), self.h.view(p)
        paths = tuple(sorted(path for path in after.tree
                             if before.tree.get(path) != after.tree[path] and after.governed(path)))
        removed = tuple(sorted(path for path in before.tree if path not in after.tree and before.governed(path)))
        return ForeignChange(entry.digest, p, paths, removed, before) if paths or removed else None

    def foreign_base(self, p: int) -> TreeView:
        """The view an absorption at ``p`` is diffed against (Manual §18.2: "the last admitted observed tree"; gate-lift
        plan R139, revision 128): a base tree under ``Σ_{p-1}``, the admitted structure at ``p``, exactly as
        ``view(p - 1)`` reads it, so ``governed``, ``removed`` and the rename evidence read the structure they read
        before. Let ``m`` be the last entry before ``p`` carrying an ``obs``:

        - when ``m`` is an accepted admission with ``C_m ≠ B_m`` (:func:`admission_effect`) whose effect ``p``'s
          ``obs`` classifies ``OVERTAKEN`` (``publication_at``), the base tree is ``tree(view(m - 1))``, the tree of
          ``m``'s own observation (a well-formed admission observes ``E`` or an equivalent publication of the pending
          effect, §22.1), never the unobserved ``C_m``;
        - otherwise ``tree(view(p - 1))``, as before R139: no entry before ``p`` carries an ``obs`` (genesis is folded
          by its baseline); ``m`` is an ordinary absorption, a records-only admission, a ``PUBLISHED`` admission or a
          fence (``F_k`` has ``B_n``'s tree, §22.3); null-``obs`` recovery entries after ``m`` carry its head forward;
          or ``p`` classifies ``m`` ``UNKNOWN`` (no ancestry reader, or one that cannot answer), which keeps the old
          base, disclosed (R87's and R100's rule for an ``UNKNOWN`` class: classification never raises).

        A buried equivalent publication of ``m`` reads ``OVERTAKEN`` (F43's conservative class, C24), so ``m``'s own
        content is then reported foreign: more intake, never less, disclosed. A constructed ``ADMISSION`` with a null
        ``obs`` is skipped by the search for ``m``; no writer emits one (§22.1), a pre-existing input-validation limit
        disclosed at L10 (R139's re-check N2)."""

        before = self.h.view(p - 1)
        m = next((k for k in range(p - 1, -1, -1) if self.h.chain.entries[k].entry.get("obs") is not None), None)
        if m is None or admission_effect(self.h, m) is None:
            return before
        from .publication import OVERTAKEN, publication_at

        if publication_at(self.h, p).classes.get(m) != OVERTAKEN:
            return before
        return TreeView(self.h.tree(m - 1), before.structure, before.manifest_path)

    def uncovered(self, change: ForeignChange) -> tuple[str, ...]:
        """The change's paths that ``ssds.unclassified`` owns bytes of now, by innermost ownership (Manual §18.2,
        §18.5; reading GR2: keyed on that unit, not on a mode)."""

        owned = self.view.unclassified_paths  # unclassified_owned's keys, without reading bytes (GR56)
        return tuple(path for path in change.paths if path in owned)

    def prospective_tenure(self, subject: str) -> bool:
        """A /4 frame tenure has identity (subject, enactment), never a fabricated ledger position."""

        return (self.frame is not None and self.h.ruleset(self.n)["system"] == CUTOVER_RULESET
                and self.frame.starts_tenure(subject))

    def tenure(self, subject: str) -> int | None:
        """``τ(s)``: the first position of the current run with an unchanged governance signature."""

        signatures = []
        for k in range(self.n + 1):
            structure = Structure(self.h.sigma(k))
            unit = structure.units.get(subject)
            if unit is None or not unit.subject:
                signatures.append(None)
                continue
            scope_id = scope_identity(unit.scope)
            signatures.append((scope_id, structure.kind(subject), tuple(sorted(self.h.mode(k, subject).items()))))
        return tenure_start(signatures)

    def tgt(self, rid: str) -> bool:
        """Target conditions (§5.2)."""

        record = self.record(rid)
        kind = record["kind"]
        if kind == "COMPLETENESS":
            target = record["target"]
            if self.membership_digest(target["scope"]) != target["membership"]:
                return False
            if record["actor_class"] == "MACHINERY":
                return target.get("analyzer") in self.analyzer_set
            return True
        if kind in ("ACCEPTANCE", "GATE_DECISION") and record["outcome"] in ("PASS", "ACCEPT"):
            target = record["target"]["subject"] if kind == "GATE_DECISION" else record["target"]
            subject = target["subject"]
            if self.mode(subject) == "NATIVE" and self.view.structure.kind(subject) in ("D1", "D2"):
                # §10.2: current only in its revision run, and only with its counting premise (reading E19)
                return self.runs.in_run(rid, subject) and self.runs.counting_premise(rid, subject, target["rev"])
        return True

    @cached_property
    def plans(self) -> Any:
        """Plans, lint and amendment classes in this state (§11, §13)."""

        from .plans import PlanFacts

        return PlanFacts(self)

    @cached_property
    def evidence(self) -> Any:
        """Evidence obligations: identity, requirement and lint (§10.2; step 9c-i)."""

        from .evidence import EvidenceFacts

        return EvidenceFacts(self)

    @cached_property
    def _authority_roots(self) -> frozenset[str]:
        """The rename-lineage roots of every unit D1 or D2 at some admitted position up to ``n``, each structure
        read once."""

        roots: set[str] = set()
        seen: set[int] = set()
        for k in range(self.n + 1):
            if id(self.h.sigma(k)) in seen:
                continue
            seen.add(id(self.h.sigma(k)))
            structure = self.h.view(k).structure
            roots |= {self.evidence.root(u) for u in structure.units if structure.kind(u) in ("D1", "D2")}
        return frozenset(roots)

    def ever_authority(self, unit: str) -> bool:
        """§6.8's "is, or has been, D1 or D2 authority" (reading F101): some unit of ``unit``'s lineage was D1 or D2
        at any admitted position, before the failure's admission included (re-check of 2d0ed5f0, answer 3, note 2)."""

        return self.evidence.root(unit) in self._authority_roots

    @cached_property
    def specs(self) -> Any:
        """Evidence specifications, their declarations, defects and lint (§17.1; step 9b)."""

        from .specs import SpecFacts

        return SpecFacts(self)

    @cached_property
    def runs(self) -> Any:
        """The revision runs of this state (§10.2)."""

        from .runs import Runs

        return Runs(self)

    def membership_digest(self, scope: Iterable[str]) -> str:
        return self.view.membership_digest(tuple(scope))

    @cached_property
    def analyzer_set(self) -> frozenset[str]:
        """The analyzer set the ruleset in force pins (§5.9): an adoption's list; else the system set a genesis
        digest names (C3, SD-149: the table of known system sets); else, for a digest the table does not know, the
        system ruleset's extension analyzers, as before C3."""

        adopted = self.h.ruleset(self.n).get("analyzers")
        if isinstance(adopted, list):
            return frozenset(adopted)
        known = KNOWN_ANALYZER_SETS.get(adopted) if isinstance(adopted, str) else None
        return known if known is not None else frozenset(analyzers.ANALYZER_SET.values())

    @cached_property
    def pem(self) -> Any:
        """The PEM reader's facts in this state (Manual §16.11 (a); gate-lift L2a)."""

        from .pem import Memory

        return Memory(self)

    # -- authorship (§5.10 (b)) --------------------------------------------------------------

    def _makers(self, transformation: str) -> list[str]:
        return self.h.makers(transformation, self.n)

    def authors(self, unit: str, rev: str) -> frozenset[str]:
        """The authors of ``(unit, rev)`` in this state: its producers through position ``n`` (§5.10 (b))."""

        return self.h.authors(unit, rev, self.n)

    # -- S1: the challenge tier (§5.3) -----------------------------------------------------

    def _rec(self, rid: str) -> dict[str, Any] | None:
        fact = self.records.get(rid)
        return fact.record if fact else None

    @lru_cache(maxsize=None)  # noqa: B019
    def restrictive(self, rid: str) -> bool:
        a = self._rec(rid)
        return bool(a and a["kind"] == "ADJUDICATION" and a["outcome"] == "UPHELD"
                    and not self.counter(a["target"]["record"]))

    @lru_cache(maxsize=None)  # noqa: B019
    def counter(self, rid: str) -> bool:
        c = self._rec(rid)
        if not c or c["kind"] != "CHALLENGE":
            return False
        key = target_key(c["target"])
        return key is not None and key in self.records and self.restrictive(key)

    @lru_cache(maxsize=None)  # noqa: B019
    def relaxer(self, rid: str) -> bool:
        y = self._rec(rid)
        if not y:
            return False
        if y["kind"] in ("WITHDRAWAL", "RISK_OVERRIDE", "CONTINUITY_ATTESTATION"):
            return True
        if y["kind"] == "ADJUDICATION":
            target = y["target"]["record"]
            return (y["outcome"] == "DISMISSED" and not self.counter(target)) or \
                (y["outcome"] == "UPHELD" and self.counter(target))
        return False

    def boundaries_after(self, rid: str) -> list[int]:
        position = self.position_of(rid) if rid in self.records else -1
        return [b for b in self.h.boundaries if b <= self.n and position < b]

    @lru_cache(maxsize=None)  # noqa: B019
    def cont(self, rid: str) -> bool:
        """``cont(x)``: held across every later loss boundary (§5.3, §23.7)."""

        return all(self.held(rid, b) for b in self.boundaries_after(rid))

    def held(self, rid: str, boundary: int) -> bool:
        loss_ids = [r for r in self.of_kind("LEDGER_LOSS") if self.position_of(r) == boundary]
        for attestation in self.of_kind("CONTINUITY_ATTESTATION"):
            record = self.record(attestation)
            if record["target"].get("loss") not in loss_ids or not self.in_force(attestation):
                continue
            listed = set(record["fields"]["listed"])
            covered = self._exposed(rid, listed)
            if (record["fields"]["scope_form"] == "COMPLEMENT" and not covered) or \
                    (record["fields"]["scope_form"] == "EXPLICIT" and covered):
                return True
        return False

    def _exposed(self, rid: str, listed: set[str]) -> bool:
        seen: set[str] = set()
        current: str | None = rid
        while current and current not in seen:
            if current in listed:
                return True
            seen.add(current)
            record = self._rec(current)
            if record is None:
                return False
            target = record["target"]
            if isinstance(target, dict) and target.get("subject") in listed:
                return True
            current = target_key(target) if isinstance(target, dict) else None
        return False

    def gate(self, rid: str) -> bool:
        return self.cont(rid) if self.relaxer(rid) else True

    @lru_cache(maxsize=None)  # noqa: B019
    def in_force(self, rid: str) -> bool:
        if not self.gate(rid):
            return False
        for c in self.targeting.get(rid, []):
            record = self.record(c)
            if record["kind"] != "CHALLENGE":
                continue
            if self.upheld(c) or (record["fields"]["blocking"] and self.open(c) and not self.counter(c)):
                return False
        return True

    @lru_cache(maxsize=None)  # noqa: B019
    def open(self, cid: str) -> bool:
        return not any(self.record(y)["kind"] in ("ADJUDICATION", "WITHDRAWAL") and self.in_force(y)
                       for y in self.targeting.get(cid, []))

    @lru_cache(maxsize=None)  # noqa: B019
    def upheld(self, cid: str) -> bool:
        return any(self.record(a)["kind"] == "ADJUDICATION" and self.record(a)["outcome"] == "UPHELD"
                   and self.in_force(a) for a in self.targeting.get(cid, []))

    def overridden(self, cid: str) -> bool:
        return self.open(cid) and any(self.record(o)["kind"] == "RISK_OVERRIDE" and self.in_force(o)
                                      for o in self.targeting.get(cid, []))

    @lru_cache(maxsize=None)  # noqa: B019
    def status1(self, key: str) -> str:
        """``REVOKED``, ``BLOCKED``, ``PROVISIONAL`` or ``CLEAR`` for a record id or triple key (§5.3)."""

        challenges = [c for c in self.targeting.get(key, []) if self.record(c)["kind"] == "CHALLENGE"]
        if any(self.upheld(c) for c in challenges):
            return "REVOKED"
        blocking_open = [c for c in challenges if self.record(c)["fields"]["blocking"] and self.open(c)]
        if any(not self.overridden(c) for c in blocking_open):
            return "BLOCKED"
        if blocking_open:
            return "PROVISIONAL"
        return "CLEAR"


def policy_refusal_detail(history: History, position: int) -> dict:
    """Reconstruct L9h's refusal from typed retained links and the previous pinned grammar, without local files."""
    entry = history.chain.entries[position]
    if entry.entry['entry_kind'] != 'ADMISSION':
        raise ValueError('not an adoption refusal receipt')
    section = entry.entry['admission']
    refused, = section['refused']
    identity = refused['record_id']
    if refused.get('object') != identity:
        raise ValueError('refusal has no retained submitted body')
    # Restrict discovery to this prefix; later objects cannot repair a missing refusal payload.
    objects = {d: data for e in history.chain.entries[:position + 1] for d, data in e.objects.items()}
    body = json.loads(objects[identity])
    if record_id(body) != identity or body.get('kind') != 'RULESET_ADOPTION':
        raise ValueError('retained body is not the submitted adoption')
    fields = body.get('fields')
    policy = fields.get('policy') if isinstance(fields, Mapping) else None
    grammar = history.ruleset(position - 1)['system']
    detail = None
    if 'SCHEMA_POLICY' in refused['reasons']:
        data = objects.get(policy)
        if data is None:
            detail = 'policy bytes withheld: safe retention could not be established'
        else:
            if 'sha256:' + hashlib.sha256(data).hexdigest() != policy:
                raise ValueError('retained selected policy identity mismatch')
            try:
                raw = _policy_toml(data)
                if type(raw.get('schema')) is not int or raw['schema'] != 1:
                    raise ValueError('policy.schema must be integer 1')
                Policy.parse(data, system=grammar)
            except (ValueError, TypeError) as exc:
                detail = str(exc)
            else:
                raise ValueError('SCHEMA_POLICY receipt does not reconstruct a grammar failure')
    return {'position': position, 'receipt': entry.digest, 'submitted': identity,
            'reasons': refused['reasons'], 'policy': policy, 'grammar': grammar, 'detail': detail}
