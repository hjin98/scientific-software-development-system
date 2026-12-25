"""The PEM reader's data-only parse (Manual §16.11 (a), §5.9; gate-lift plan §4.2 L2a; S-10 item 1).

Bytes in, facts out: the root's facts, each family's and notice's facts and its record identity, and the stage
cause when the bytes cannot be read with certainty (``UNPARSEABLE`` or ``UNSUPPORTED_SCHEMA``). The front matter and
every ``yaml pem-family`` / ``yaml pem-notice`` block go through a ``yaml.SafeLoader`` subclass that rejects
duplicate keys, so no tag constructs an object. None of the project validator's semantic or Git checks runs here
(maturity, counterevidence, route health): those are PEM governance's, and the acceptance judged them. The format is
the PEM schema owner's (``source/shared/references/project-engineering-memory-schema.md``); names only the
validator spells (``authority_binding``, ``authority_owner``, ``normative_status``, a notice's ``owner``) are read as
it spells them (S-10 §O-3). The reader is not schema authority: what it cannot read with certainty is a cause, never
a guess. Which publication, which files and which overlay are derivation's (``ssds.derivation.pem``).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Any

import yaml

from .reading import total

ANALYZER_ID = "ssds.analyzer.pem/1"
#: The default discovery root at the repository root (the PEM schema owner; Manual §16.11 (a)).
ROOT_PATH = "PROJECT-ENGINEERING-MEMORY.md"
SCHEMA_VERSION = 1

UNPARSEABLE, UNSUPPORTED_SCHEMA = "UNPARSEABLE", "UNSUPPORTED_SCHEMA"

FAMILY_KINDS = frozenset({"FAILURE_FAMILY", "SUCCESS_PATTERN", "DISCOVERY", "PRESERVATION_CAPABILITY"})
STATES = frozenset({"CURRENT", "REVIEW_REQUIRED", "STALE_OR_INAPPLICABLE", "RETIRED"})
AUTHORITY_BINDINGS = frozenset({"EVIDENCE_ONLY", "AUTHORITY_BOUND", "PROPOSED_FOR_PROMOTION"})
BINDING_HEALTH = frozenset({"HEALTHY", "REVIEW_REQUIRED", "UNAVAILABLE", "RETIRED"})
LINEAGE_RELATIONS = frozenset({"SUPERSEDES", "SPLIT_FROM", "MERGED_FROM", "REPLACES"})
COVERAGE_STATES = frozenset({"UNINITIALIZED", "PARTIAL", "RECONCILED_FOR_DECLARED_SCOPE"})
NON_AUTHORITATIVE = "NON_AUTHORITATIVE"
#: The root facts S-10 item 1 reads. ``repository`` may be absent (a root naming none is foreign, not an error;
#: S-10 revision 6's check) and ``detail_files`` defaults to ``[]`` (the schema's own default).
REQUIRED_ROOT = ("memory_schema_version", "project_id", "scope", "coverage_state", "coverage_basis", "accepted_base",
                 "candidate_overlay")
#: The partition's basis members that must equal the root's (a mixed revision otherwise; the validator's form).
PARTITION_BASIS = ("project_id", "repository", "scope", "accepted_base", "candidate_overlay")

_FRONT = re.compile(r"\A---\n(?P<yaml>.*?)\n---\n", re.DOTALL)
#: Headings with ``###`` read as exactly three digits (reading R5): a longer id matches no heading, so its block is
#: counted unmatched and the document is ``UNPARSEABLE``, which fails closed.
_BLOCKS = (
    ("family", re.compile(r"^###\s+(?P<heading_id>(?:FF|SP|DS|PC)-[0-9]{3})\s+(?:—|-)\s+.*?\n"
                          r"(?:(?!^###\s).)*?^```yaml pem-family[ \t]*\n(?P<yaml>.*?)^```[ \t]*$",
                          re.MULTILINE | re.DOTALL), re.compile(r"^```yaml pem-family[ \t]*$", re.MULTILINE)),
    ("notice", re.compile(r"^###\s+(?P<heading_id>NT-[0-9]{3})\s+(?:—|-)\s+.*?\n"
                          r"(?:(?!^###\s).)*?^```yaml pem-notice[ \t]*\n(?P<yaml>.*?)^```[ \t]*$",
                          re.MULTILINE | re.DOTALL), re.compile(r"^```yaml pem-notice[ \t]*$", re.MULTILINE)),
)
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """The safe loader: no tag constructs an object; a duplicate mapping key is refused (S-10 item 1)."""


def _unique_mapping(loader: yaml.SafeLoader, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
    loader.flatten_mapping(node)
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError:  # an unhashable key
            raise yaml.constructor.ConstructorError("while constructing a mapping", node.start_mark,
                                                    "found an unhashable key", key_node.start_mark) from None
        if duplicate:
            raise yaml.constructor.ConstructorError("while constructing a mapping", node.start_mark,
                                                    f"found duplicate key {key!r}", key_node.start_mark)
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_UniqueKeySafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


class _Unreadable(ValueError):
    def __init__(self, cause: str, detail: str) -> None:
        super().__init__(detail)
        self.cause = cause


def _load(text: str, where: str) -> Any:
    try:
        return yaml.load(text, Loader=_UniqueKeySafeLoader)  # noqa: S506 - the safe loader subclass
    except yaml.YAMLError as exc:
        raise _Unreadable(UNPARSEABLE, f"{where}: {exc}") from None


@dataclass(frozen=True)
class Entry:
    """One family or notice as S-10 item 1 reads it."""

    id: str
    kind: str  # the family kind, or NOTICE
    state: str
    binding: str  # ``authority_binding``; a notice's ``normative_status``
    owners: tuple[str, ...]  # owner routes, unparsed: ``authority_owner``; a non-NON_AUTHORITATIVE notice's ``owner``
    tags: tuple[str, ...]  # the string items of ``applicability``
    lineage: tuple[tuple[str, str], ...]  # (type, target) of each lineage-typed relation
    binding_health: str | None  # as declared
    identity: str  # the record identity: sha256 of the canonical record block's bytes
    evidence: tuple[str, ...] = ()  # its evidence routes, unparsed (``evidence_routes``; S-10 item 5)


@dataclass(frozen=True)
class DetailFile:
    path: str
    sha256: str | None  # None: declared without a digest, which cannot be shown coherent (S-10 §O-2)


@dataclass(frozen=True)
class Document:
    """One PEM file read: its facts, or the stage cause it fails at."""

    cause: str | None  # None, UNPARSEABLE or UNSUPPORTED_SCHEMA
    detail: str = ""
    facts: dict[str, Any] = field(default_factory=dict)  # front-matter facts (root or partition)
    entries: tuple[Entry, ...] = ()
    detail_files: tuple[DetailFile, ...] = ()

    @property
    def readable(self) -> bool:
        return self.cause is None


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _entry(label: str, heading: str, body: str, row: Any) -> Entry:
    where = f"{label} {heading}"
    if not isinstance(row, dict):
        raise _Unreadable(UNPARSEABLE, f"{where}: the record is not a mapping")
    if row.get("id") != heading:
        raise _Unreadable(UNPARSEABLE, f"{where}: heading id {heading} != record id {row.get('id')!r}")
    state = row.get("state")
    if state not in STATES:
        raise _Unreadable(UNPARSEABLE, f"{where}: state {state!r} outside its enumeration")
    if label == "family":
        kind = row.get("kind")
        if kind not in FAMILY_KINDS:
            raise _Unreadable(UNPARSEABLE, f"{where}: kind {kind!r} outside its enumeration")
        binding = row.get("authority_binding")
        if binding not in AUTHORITY_BINDINGS:
            raise _Unreadable(UNPARSEABLE, f"{where}: authority_binding {binding!r} outside its enumeration")
        owner = row.get("authority_owner")
        if owner is not None and not _text(owner):
            raise _Unreadable(UNPARSEABLE, f"{where}: authority_owner is not a route string")
        owners = (owner,) if owner is not None else ()
    else:
        kind = "NOTICE"
        binding = row.get("normative_status")
        if not _text(binding):
            raise _Unreadable(UNPARSEABLE, f"{where}: normative_status missing")
        owners = ()
        if binding != NON_AUTHORITATIVE:
            if not _text(row.get("owner")):
                raise _Unreadable(UNPARSEABLE, f"{where}: a normative notice's owner missing")
            owners = (row["owner"],)
    applicability = row.get("applicability")
    if not isinstance(applicability, list):
        raise _Unreadable(UNPARSEABLE, f"{where}: applicability missing or not a list")
    relations = row.get("relations", [])
    if relations is None:
        relations = []
    if not isinstance(relations, list):
        raise _Unreadable(UNPARSEABLE, f"{where}: relations is not a list")
    lineage = []
    for relation in relations:
        if not isinstance(relation, dict):
            raise _Unreadable(UNPARSEABLE, f"{where}: a relation is not a mapping")
        if relation.get("type") in LINEAGE_RELATIONS:
            if not isinstance(relation.get("target"), str):
                raise _Unreadable(UNPARSEABLE, f"{where}: a lineage relation names no target")
            lineage.append((relation["type"], relation["target"]))
    health = row.get("binding_health")
    if health is not None and health not in BINDING_HEALTH:
        raise _Unreadable(UNPARSEABLE, f"{where}: binding_health {health!r} outside its enumeration")
    identity = "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()
    return Entry(heading, kind, state, binding, tuple(owners), tuple(t for t in applicability if isinstance(t, str)),
                 tuple(lineage), health, identity, evidence_routes(row))


def _strings(value: Any) -> list[str]:
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


def _member(value: Any, key: str) -> Any:
    return value.get(key) if isinstance(value, dict) else None


def evidence_routes(row: Any) -> tuple[str, ...]:
    """The evidence routes of one record as the project validator collects a family's material routes
    (``source/project_engineering_memory.py`` ``_material_routes``), owner routes apart, and a notice's ``evidence``:
    the read names are the validator's, read as it spells them for the PEM schema owner to confirm (S-10 §O-3). Only
    the strings are collected, unparsed, in record order, each once; which of them a state can decide is derivation's
    (S-10 item 5: "a local route's ``REVISION:path`` exists or does not"). The record identity covers their bytes
    whatever is collected here."""

    if not isinstance(row, dict):
        return ()
    out = _strings(row.get("evidence"))
    for bucket in ("occurrences", "applications"):
        for raw in row.get(bucket) if isinstance(row.get(bucket), list) else []:
            for assessment in _member(raw, "assessments") if isinstance(_member(raw, "assessments"), list) else []:
                out += _strings(_member(assessment, "evidence"))
            out += _strings(_member(raw, "cause_evidence"))
            recurrence = _member(raw, "recurrence_basis")
            out += _strings(_member(recurrence, "repair_acceptance_evidence"))
            out += _strings(_member(_member(recurrence, "chronology_assessment"), "evidence"))
    obligations = _member(row.get("maturity_basis"), "obligations")
    for obligation in obligations if isinstance(obligations, list) else []:
        out += _strings(_member(obligation, "evidence"))
    out += _strings(_member(row.get("comparative_basis"), "evidence"))
    authority = row.get("comparative_authority")
    if isinstance(_member(authority, "owner"), str):
        out.append(authority["owner"])
    out += _strings(_member(authority, "evidence"))
    out += _strings(row.get("authority_evidence"))
    for key in ("temperature_override", "counterevidence_search", "semantic_reconciliation"):
        out += _strings(_member(row.get(key), "evidence"))
    return tuple(dict.fromkeys(out))


def _entries(text: str) -> tuple[Entry, ...]:
    out: dict[str, Entry] = {}
    for label, regex, fence in _BLOCKS:
        matched = 0
        for match in regex.finditer(text):
            matched += 1
            heading, body = match.group("heading_id"), match.group("yaml")
            entry = _entry(label, heading, body, _load(body, f"{label} {heading}"))
            if entry.id in out:
                raise _Unreadable(UNPARSEABLE, f"duplicate id {entry.id}")
            out[entry.id] = entry
        if len(fence.findall(text)) != matched:
            raise _Unreadable(UNPARSEABLE, f"a yaml pem-{label} block without its one canonical heading")
    return tuple(out.values())


def _front(text: str) -> dict[str, Any]:
    match = _FRONT.search(text)
    if not match:
        raise _Unreadable(UNPARSEABLE, "no YAML front matter")
    data = _load(match.group("yaml"), "front matter")
    if not isinstance(data, dict):
        raise _Unreadable(UNPARSEABLE, "the front matter is not a mapping")
    return data


def _detail_files(raw: Any) -> tuple[DetailFile, ...]:
    if raw is None:
        return ()
    if not isinstance(raw, list):
        raise _Unreadable(UNPARSEABLE, "detail_files is not a list")
    out = []
    for item in raw:
        digest = None
        if isinstance(item, dict):
            if set(item) - {"path", "sha256"} or not isinstance(item.get("sha256"), str) \
                    or not _SHA256.fullmatch(item["sha256"]):
                raise _Unreadable(UNPARSEABLE, f"detail_files entry {item!r}: path and a lowercase sha256")
            path, digest = item.get("path"), item["sha256"]
        else:
            path = item
        if not isinstance(path, str) or not path or path.startswith(("/", "~")) or "\\" in path \
                or ".." in path.split("/") or not path.lower().endswith(".md"):
            raise _Unreadable(UNPARSEABLE, f"detail_files entry {item!r}: a repository-relative Markdown path")
        out.append(DetailFile(path, digest))
    if len({d.path for d in out}) != len(out):
        raise _Unreadable(UNPARSEABLE, "detail_files names a path twice")
    return tuple(out)


def _schema(facts: dict[str, Any]) -> None:
    version = facts.get("memory_schema_version")
    if type(version) is not int or version != SCHEMA_VERSION:  # noqa: E721 - True is no schema version
        raise _Unreadable(UNSUPPORTED_SCHEMA, f"memory_schema_version {version!r}; supported {SCHEMA_VERSION}")


def _unparseable(error: Exception, _data: bytes) -> Document:
    return Document(UNPARSEABLE, type(error).__name__)


def _decode(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise _Unreadable(UNPARSEABLE, f"not UTF-8: {exc}") from None


@total(_unparseable)
def read_root(data: bytes) -> Document:
    """The root file's facts (S-10 item 1). Stage 3 (``UNPARSEABLE``: front matter, blocks, a heading/id mismatch,
    a duplicate id, a read fact missing or outside its enumeration) runs before stage 4 (``UNSUPPORTED_SCHEMA``),
    the pipeline order item 1 fixes."""

    try:
        text = _decode(data)
        front = _front(text)
        missing = [k for k in REQUIRED_ROOT if front.get(k) in (None, "", [], {})]
        if missing:
            raise _Unreadable(UNPARSEABLE, f"root facts missing: {', '.join(missing)}")
        for key in ("project_id", "scope"):
            if not _text(front[key]):
                raise _Unreadable(UNPARSEABLE, f"{key} is not text")
        if front["coverage_state"] not in COVERAGE_STATES:
            raise _Unreadable(UNPARSEABLE, f"coverage_state {front['coverage_state']!r} outside its enumeration")
        if "repository" in front and front["repository"] is not None and not isinstance(front["repository"], str):
            raise _Unreadable(UNPARSEABLE, "repository is not a string")
        details = _detail_files(front.get("detail_files"))
        entries = _entries(text)
        _schema(front)
    except _Unreadable as unreadable:
        return Document(unreadable.cause, str(unreadable))
    facts = {k: front.get(k) for k in ("memory_schema_version", "project_id", "repository", "scope",
                                       "coverage_state", "coverage_basis", "accepted_base", "candidate_overlay")}
    return Document(None, "", facts, entries, details)


@total(_unparseable)
def read_partition(data: bytes) -> Document:
    """A detail file: ``pem_partition: true``, schema 1, its basis members, and its entries."""

    try:
        text = _decode(data)
        front = _front(text)
        if front.get("pem_partition") is not True or "memory_schema_version" not in front:
            raise _Unreadable(UNPARSEABLE, "not a PEM partition (pem_partition and memory_schema_version)")
        entries = _entries(text)
        _schema(front)
    except _Unreadable as unreadable:
        return Document(unreadable.cause, str(unreadable))
    return Document(None, "", {k: front.get(k) for k in PARTITION_BASIS}, entries)


#: An owner or overlay-base route: ``SOURCE@REVISION:path[#locator]`` (the PEM grammar as S-10 item 3 settles it).
#: ``SOURCE`` runs to the first ``@`` and may hold a ``:``, so a declared ``https://`` spelling is a source (S-10 item 3;
#: ``route_from_another_declared_spelling_names_this_project``; SD-239). The protocol validator's ``ROUTE_RE``
#: (``source/project_engineering_memory.py:52``) excludes ``:`` from ``SOURCE``; it is not schema authority (the
#: schema owner's own words), and the mismatch is reported to its owner, not copied here. A source holding ``@`` is
#: ambiguous in this grammar and splits at its first ``@``: the scp form as before, while a URL with userinfo
#: (``ssh://git@host/...``), unparsed before and so ``UNRESOLVED``, now reads its source as ``ssh://git``, which names
#: another source (``EXTERNAL``). Both are the schema owner's.
ROUTE_RE = re.compile(r"^(?P<source>[^@\s]+)@(?P<revision>[^:\s]+):(?P<path>[^#\s]+)(?:#(?P<locator>.+))?$")


def parse_route(value: Any) -> tuple[str, str, str, str | None] | None:
    """``(source, revision, path, locator)``, or None when ``value`` is not a route in the grammar."""

    if not isinstance(value, str):
        return None
    match = ROUTE_RE.fullmatch(value.strip())
    if not match:
        return None
    path = match.group("path")
    if path.startswith(("/", "~")) or "\\" in path or ".." in path.split("/"):
        return None
    locator = match.group("locator")
    if locator is not None and not locator.strip():
        return None
    return match.group("source"), match.group("revision"), path, locator.strip() if locator else None


__all__ = ["ANALYZER_ID", "DetailFile", "Document", "Entry", "PARTITION_BASIS", "ROOT_PATH", "UNPARSEABLE",
           "UNSUPPORTED_SCHEMA", "evidence_routes", "parse_route", "read_partition", "read_root"]
