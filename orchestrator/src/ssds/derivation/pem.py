"""The PEM reader's derivation (Manual §16.11 (a); gate-lift plan §4.2 L2a; S-10 item 1, readings R13-R16).

What memory machinery reads, in a state: the PEM subject (``[pem_root]``, or R14's default: the unit owning
``PROJECT-ENGINEERING-MEMORY.md`` in the evaluated state, and its subject); the accepted publication (the revision
named by the PEM subject's latest standing acceptance in its current tenure, by an actor ``[pem] acceptors`` names,
C1; never a candidate's or an absorbed change's, A10 §7 #15); the content of that revision, read through the
caller's ``TreeSource``; the partitions its root declares; the overlay, the PEM content of the evaluated state where
it differs, composed per R16; the foreign rule over the repository identities the ledger declares (A11 §4.9); and
the reader state, ``READABLE`` or ``UNREADABLE`` with the first failing cause in pipeline order.

PEM facts are S3: derived here and cached only in derivation's own objects, never stored in a record (P3). They are
derived at a position only when the analyzer set in force there pins the PEM reader (C3, SD-149; §5.9). Commit
ancestry is read only through ``History.ancestry`` (R15); an unknown answer leaves a route unresolved.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from ssds import analyzers
from ssds.content import RESIDUAL_SUFFIX, SYSTEM_UNITS, Structure, TreeView, decl_from_json
from ssds.ledger.read import PEM_READER_CAUSES

from .outcomes import PASSING

READER = analyzers.pem.ANALYZER_ID
ROOT_PATH = analyzers.pem.ROOT_PATH
READABLE, UNREADABLE = "READABLE", "UNREADABLE"
CAUSES = PEM_READER_CAUSES  # pipeline order (S-10 item 1)
(NO_ACCEPTED_PUBLICATION, ABSENT, UNPARSEABLE, UNSUPPORTED_SCHEMA, PARTIAL_COMPOSITION,
 CONFLICTING_COMPOSITION) = CAUSES
#: The publication's kind per governance mode (§16.11 (a)): an ``ACCEPTANCE`` of a NATIVE subject, a
#: ``LEGACY_ACCEPTANCE`` of a LEGACY(p) or UNGOVERNED one; an UNCLASSIFIED subject has none.
PUBLICATION_KIND = {"NATIVE": "ACCEPTANCE", "LEGACY": "LEGACY_ACCEPTANCE", "UNGOVERNED": "LEGACY_ACCEPTANCE"}


def pinned(s: Any) -> bool:
    """The analyzer set in force at ``s``'s position pins the PEM reader (C3, SD-149)."""

    return READER in s.analyzer_set


@dataclass(frozen=True)
class PemRoot:
    """The PEM subject, its root unit and its declared partition units; ``explicit`` for a ``[pem_root]`` table."""

    subject: str
    root: str
    partitions: tuple[str, ...]
    explicit: bool


def whole_owner(view: TreeView, path: str) -> str | None:
    """S-10 item 3's "innermost unit owning the whole file" in ``view``: the innermost unit that is, or contains by
    membership, the owner of every byte of ``path`` (a composite's residual read as the composite). None when the
    path is absent or ungoverned, when no one unit contains all its owners, or when that unit is reserved (§1.8)."""

    structure = view.structure
    chains = []
    for owner in {segment.owner for segment in view.ownership.get(path, ())}:
        if owner.endswith(RESIDUAL_SUFFIX):
            owner = owner[: -len(RESIDUAL_SUFFIX)]
        if owner not in structure.units:
            return None  # an uncovered piece: no unit owns it
        chains.append((owner, *structure.ancestors(owner)))
    if not chains:
        return None
    common = next((u for u in chains[0] if all(u in chain for chain in chains[1:])), None)
    return common if common is not None and common not in SYSTEM_UNITS else None


def pem_root(s: Any) -> PemRoot | None:
    """The PEM root a state names (R14): an explicit ``[pem_root]``; else the unit owning ``ROOT_PATH`` in the
    evaluated state, with its subject; else None, and no PEM fact is derived (R2)."""

    from .state import policy_at

    policy = policy_at(s.h, s.n)
    if policy is None:
        return None  # a stored policy this parser refuses: the safe side, as every reader of it
    table = policy.pem_root
    if table is not None:
        return PemRoot(table["subject"], table["root"], tuple(table["partitions"]), True)
    owner = whole_owner(s.view, ROOT_PATH)
    subject = s.view.structure.subj(owner) if owner is not None else None
    return PemRoot(subject, owner, (), False) if subject is not None and owner is not None else None


def pem_root_problems(structure: Structure | dict, policy: Any) -> tuple[str, ...]:
    """R14's adoption check of an explicit ``[pem_root]``, run with genesis's structure checks: the subject is a
    declared subject, and the root and every partition lie in it (S-10 item 1: "spanning more than one subject fail
    ruleset adoption"). No check for the default reading, whose partitions are content (disclosed, plan §4.2)."""

    table = getattr(policy, "pem_root", None)
    if table is None:
        return ()
    if isinstance(structure, dict):
        structure = Structure(decl_from_json(structure))
    units, subject = structure.units, table["subject"]
    out = []
    if subject not in units or not units[subject].subject:
        out.append(f"PEM_ROOT {subject}: the [pem_root] subject is not a declared subject")
    for uid in (table["root"], *table["partitions"]):
        if uid not in units or structure.subj(uid) != subject:
            out.append(f"PEM_ROOT {uid}: [pem_root] names a unit outside its subject {subject}")
    return tuple(out)


def ungoverned_pem_subject(s: Any, subject: str) -> bool:
    """R13: ``subject`` is the PEM subject ``s`` names, it is UNGOVERNED, and the ruleset in force pins the reader,
    so a ``LEGACY_ACCEPTANCE`` of it names its publication (§16.11 (a); §19.1's UNGOVERNED row: it never enters
    ``ACC(s)``)."""

    if s.mode(subject) != "UNGOVERNED" or not pinned(s):
        return False
    named = pem_root(s)
    return named is not None and named.subject == subject


def declared_repositories(s: Any) -> tuple[str, ...]:
    """The repository identities the ledger declares in the state (Manual §19.9; A11): genesis's list, the only one
    in force on any ledger until L8 builds ``REPOSITORY_IDENTITY`` and ``PROJECT_FORK.repositories``."""

    genesis = s.h.chain.genesis or {}
    return tuple((genesis.get("fields") or {}).get("repositories") or ())


def foreign(root: dict[str, Any], declared: tuple[str, ...]) -> bool:
    """A root is foreign unless its ``repository`` is a declared identity, compared exactly (§16.11 (a) as amended by
    A11); its ``project_id`` is never compared, and a root naming no repository is foreign."""

    repository = root.get("repository")
    return not isinstance(repository, str) or repository not in declared


def contained_at(h: Any, n: int, commit: str) -> int | None:
    """R15: the first admitted position at or before ``n`` whose head contains ``commit``, read through
    ``History.ancestry`` alone; position 0 is genesis's head, so a revision only it contains predates genesis
    (``Σ_0``). None when no head contains it, or when an answer before the first containing head is unknown (no
    graph, or an unreadable one): unresolved, never resolved."""

    if h.ancestry is None or not isinstance(commit, str) or not commit:
        return None
    asked: set[str] = set()
    for k in range(n + 1):
        head = h.head(k)
        if head in asked:
            continue
        asked.add(head)
        answer = True if head == commit else h.ancestry(commit, head)
        if answer is None:
            return None
        if answer:
            return k
    return None


@dataclass(frozen=True)
class Read:
    """One PEM document set read in a view: the root's facts and every family and notice, root and partitions."""

    root: dict[str, Any]
    entries: dict[str, Any]  # id -> analyzers.pem.Entry
    files: tuple[tuple[str, bytes], ...]  # (path, bytes): the root file, then each declared partition
    partitions: tuple[str, ...]  # the units owning the declared detail files


@dataclass(frozen=True)
class Facts:
    """The PEM facts of one state (§16.11 (a)): the reader state and what it read."""

    subject: str
    root: str
    explicit: bool
    state: str  # READABLE or UNREADABLE
    cause: str | None
    acceptance: str | None = None  # the acceptance naming the publication
    publication: str | None = None  # the PEM subject's accepted revision
    overlay: str | None = None  # the PEM subject's revision in this state, where its PEM content differs
    base: Read | None = None
    candidate: Read | None = None
    foreign: bool | None = None  # the publication's root (§16.11 (a))
    detail: str = ""
    partitions: tuple[str, ...] = field(default=())

    @property
    def readable(self) -> bool:
        return self.state == READABLE


def _first(causes: list[str]) -> str:
    return min(causes, key=CAUSES.index)


class Memory:
    """The PEM reader in one state, a function of the ledger and the content it names."""

    def __init__(self, s: Any) -> None:
        self.s = s

    @cached_property
    def named(self) -> PemRoot | None:
        """The PEM root, when the reader is pinned here and a root is named (R2, R14); else None."""

        return pem_root(self.s) if pinned(self.s) else None

    # -- the accepted publication (§16.11 (a); #15) ----------------------------------------------------------

    def _admitted(self, rid: str) -> bool:
        """``rid`` acts in the admitted state: admitted, or enacted by an integrated transformation. A candidate's
        record acting only in its own frame names no publication (A10 §7 #15)."""

        s = self.s
        frame = s.record(rid)["frame"]
        return frame == "ADMITTED" or s.enactment(frame["transformation"]) in s.integrated

    @cached_property
    def acceptance(self) -> str | None:
        """The PEM subject's latest standing acceptance in its current tenure, of its mode's kind, by an actor
        ``[pem] acceptors`` names. Standing: not superseded and not revoked (§19.3's "stands until its own author
        supersedes it or an upheld challenge disposes of it"), each read in the admitted state."""

        s, named = self.s, self.named
        if named is None:
            return None
        units = s.view.structure.units
        if named.subject not in units or not units[named.subject].subject:
            return None
        kind = PUBLICATION_KIND.get(s.mode(named.subject))
        tenure = s.tenure(named.subject)
        policy = s.policy
        if kind is None or tenure is None or not policy.pem_acceptors:
            return None
        scope_id = s.view.scope_id(named.subject)
        found = None
        for rid in s.of_kind(kind):
            record = s.record(rid)
            target = record["target"] if isinstance(record["target"], dict) else {}
            if (target.get("subject"), target.get("scope_id")) != (named.subject, scope_id) \
                    or record["outcome"] != PASSING[kind] or s.position_of(rid) < tenure or not self._admitted(rid):
                continue
            if any(self._admitted(x) for x in s.supersessions.get(rid, [])) or s.status1(rid) == "REVOKED":
                continue
            if record["actor"] in policy.pem_acceptors or f"class:{record['actor_class']}" in policy.pem_acceptors:
                found = rid  # in position order: the latest wins
        return found

    def _located(self, rid: str) -> TreeView | None:
        """The view holding the accepted revision's content: the acceptance's own position where the subject held
        that revision there (an admitted acceptance names the current triple), else the first position at or
        before this one that produced it; None when no admitted position held it."""

        s, subject = self.s, self.named.subject  # type: ignore[union-attr]
        rev = s.record(rid)["target"].get("rev")
        view = s.h.view(s.position_of(rid))
        if subject in view.structure.units and view.rev(subject) == rev:
            return view
        for k, _ in s.h.productions.get((subject, rev), ()):
            if k <= s.n:
                return s.h.view(k)
        return None

    # -- reading one document set ------------------------------------------------------------------------------

    def _in_subject(self, view: TreeView, owner: str | None) -> bool:
        return owner is not None and view.structure.subj(owner) == self.named.subject  # type: ignore[union-attr]

    def read(self, view: TreeView) -> tuple[str | None, Read | None, str]:
        """Stages 2-5 of S-10 item 1 in ``view``: ``ABSENT`` (no root file, or not the PEM root's), the analyzer's
        ``UNPARSEABLE`` and ``UNSUPPORTED_SCHEMA``, then ``PARTIAL_COMPOSITION`` (a declared partition missing, its
        digest undeclared or unmatched, its owner outside the PEM subject, or its basis unlike the root's). The cause
        is the first in pipeline order among those found."""

        named = self.named
        assert named is not None
        entry = view.tree.get(ROOT_PATH)
        owner = whole_owner(view, ROOT_PATH)
        if entry is None or (owner != named.root if named.explicit else not self._in_subject(view, owner)):
            return ABSENT, None, f"no root file {ROOT_PATH} of the PEM root here"
        doc = analyzers.pem.read_root(entry.data)
        if doc.cause is not None:
            return doc.cause, None, doc.detail
        entries = {e.id: e for e in doc.entries}
        files = [(ROOT_PATH, entry.data)]
        causes, details, partitions = [], [], []
        for declared in doc.detail_files:
            data = view.tree.get(declared.path)
            part_owner = whole_owner(view, declared.path)
            if data is None or declared.sha256 is None \
                    or hashlib.sha256(data.data).hexdigest() != declared.sha256:
                causes.append(PARTIAL_COMPOSITION)
                details.append(f"{declared.path}: missing, undeclared digest or digest not matched")
                continue
            if not self._in_subject(view, part_owner):
                causes.append(PARTIAL_COMPOSITION)
                details.append(f"{declared.path}: its unit lies outside the PEM subject")
                continue
            part = analyzers.pem.read_partition(data.data)
            if part.cause is not None:
                causes.append(part.cause)
                details.append(f"{declared.path}: {part.detail}")
                continue
            if any(part.facts.get(k) != doc.facts.get(k) for k in analyzers.pem.PARTITION_BASIS):
                causes.append(PARTIAL_COMPOSITION)
                details.append(f"{declared.path}: its basis differs from the root's (a mixed revision)")
                continue
            for e in part.entries:
                if e.id in entries:
                    causes.append(UNPARSEABLE)
                    details.append(f"duplicate id {e.id} in {declared.path}")
                entries.setdefault(e.id, e)
            files.append((declared.path, data.data))
            partitions.append(part_owner)
        if causes:
            return _first(causes), None, "; ".join(details)
        return None, Read(doc.facts, entries, tuple(files), tuple(dict.fromkeys(partitions))), ""

    # -- the overlay (R16) -------------------------------------------------------------------------------------

    def composes(self, base: Read, candidate: Read) -> str | None:
        """Why ``candidate`` does not compose over ``base`` (R16), or None: its ``candidate_overlay`` is
        ``{identity, based_on_accepted_pem}``; that base is a route naming this project, with no locator, whose
        revision an admitted head contains (R15) and whose bytes at its path equal the publication's root bytes;
        and every entry of the publication is still present, retired explicitly, never by omission."""

        s = self.s
        declared = candidate.root.get("candidate_overlay")
        if not isinstance(declared, dict) or "based_on_accepted_pem" not in declared:
            return "the overlay names no base (a free string, S-10 §O-1)"
        route = analyzers.pem.parse_route(declared["based_on_accepted_pem"])
        if route is None:
            return "the overlay's base is not a route"
        source, revision, path, locator = route
        repositories = declared_repositories(s)
        if foreign(candidate.root, repositories) or source not in repositories:
            return "the overlay's base does not name this project"
        if locator is not None:
            return "the overlay's base carries a locator; only a whole root file is compared"
        if contained_at(s.h, s.n, revision) is None:
            return "the overlay's base revision is not contained by an admitted head (unresolved)"
        try:
            located = s.h.trees(revision).get(path)
        except (KeyError, ValueError, OSError, RuntimeError):
            located = None
        if located is None or located.data != base.files[0][1]:
            return "the overlay's base bytes are not the publication's root bytes"
        omitted = sorted(set(base.entries) - set(candidate.entries))
        if omitted:
            return f"the overlay omits {', '.join(omitted)}: retirement is explicit"
        return None

    # -- the reader state ----------------------------------------------------------------------------------------

    @cached_property
    def facts(self) -> Facts | None:
        """The reader state and what it read; None when no PEM fact is derived here (the reader unpinned, or no PEM
        root named)."""

        s, named = self.s, self.named
        if named is None:
            return None
        common = {"subject": named.subject, "root": named.root, "explicit": named.explicit}
        rid = self.acceptance
        if rid is None:
            return Facts(**common, state=UNREADABLE, cause=NO_ACCEPTED_PUBLICATION, partitions=named.partitions)
        publication = s.record(rid)["target"]["rev"]
        common.update(acceptance=rid, publication=publication)
        located = self._located(rid)
        if located is None:
            return Facts(**common, state=UNREADABLE, cause=ABSENT, detail="the accepted revision is not located")
        cause, base, detail = self.read(located)
        if cause is not None or base is None:
            return Facts(**common, state=UNREADABLE, cause=cause, detail=detail)
        common.update(base=base, foreign=foreign(base.root, declared_repositories(s)),
                      partitions=named.partitions if named.explicit else base.partitions)
        if s.view is located:
            return Facts(**common, state=READABLE, cause=None)
        cause, candidate, detail = self.read(s.view)
        if cause is not None or candidate is None:
            overlay = s.view.rev(named.subject) if named.subject in s.view.structure.units else None
            return Facts(**common, overlay=overlay, state=UNREADABLE, cause=cause, detail=detail)
        if candidate.files == base.files:
            return Facts(**common, state=READABLE, cause=None)
        common.update(overlay=s.view.rev(named.subject), candidate=candidate)
        why = self.composes(base, candidate)
        if why is not None:
            return Facts(**common, state=UNREADABLE, cause=CONFLICTING_COMPOSITION, detail=why)
        return Facts(**common, state=READABLE, cause=None)


__all__ = ["ABSENT", "CAUSES", "CONFLICTING_COMPOSITION", "Facts", "Memory", "NO_ACCEPTED_PUBLICATION",
           "PARTIAL_COMPOSITION", "PemRoot", "READABLE", "READER", "Read", "ROOT_PATH", "UNPARSEABLE", "UNREADABLE",
           "UNSUPPORTED_SCHEMA", "contained_at", "declared_repositories", "foreign", "pem_root", "pem_root_problems",
           "pinned", "ungoverned_pem_subject", "whole_owner"]
