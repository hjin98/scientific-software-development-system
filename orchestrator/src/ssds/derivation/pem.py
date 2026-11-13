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
import re
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from ssds import analyzers
from ssds.content import RESIDUAL_SUFFIX, SYSTEM_UNITS, Span, Structure, TreeView, decl_from_json, jcs, named_spans
from ssds.ledger.read import PEM_READER_CAUSES

from .history import repositories_at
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

    return _common_owner(view, {segment.owner for segment in view.ownership.get(path, ())})


def span_owner(view: TreeView, path: str, start: int, end: int) -> str | None:
    """Catalogue §1.11's "the unit that owns that region in Σ (innermost ownership)" for the byte range
    ``[start, end)`` of ``path``: the innermost unit containing the owner of every byte of it (an empty range: the
    owner at ``start``), read as ``whole_owner`` reads a whole file."""

    segments = view.ownership.get(path, ())
    if start == end:
        owners = {s.owner for s in segments if s.start <= start < s.end or s.start == s.end == start}
    else:
        owners = {s.owner for s in segments if s.start < end and start < s.end}
    return _common_owner(view, owners)


def _common_owner(view: TreeView, owners: set[str]) -> str | None:
    structure = view.structure
    chains = []
    for owner in owners:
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
    """The repository identities the ledger declares in the state (Manual §19.9; A11 §4.7): the list in force at its
    position, genesis's until a ``REPOSITORY_IDENTITY`` or ``PROJECT_FORK`` replaces it (gate-lift plan R168). Its
    four consumers (the overlay base, the foreign predicate, the routes and the evidence) read it unchanged."""

    return repositories_at(s.h.chain, s.n)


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
    # (path, SHA-256 of its bytes): the root file, then each declared partition. Digests, never the bytes, so no derived
    # object holds lesson text (§16.11 (i); A10 §7 #13; gate-lift L2f)
    files: tuple[tuple[str, str], ...]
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
        for k, _ in s.h.produced(subject, rev, s.n):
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
        files = [(ROOT_PATH, hashlib.sha256(entry.data).hexdigest())]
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
            files.append((declared.path, hashlib.sha256(data.data).hexdigest()))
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
        if located is None or hashlib.sha256(located.data).hexdigest() != base.files[0][1]:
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

    # -- L2d: owner routes (S-10 item 3; R15) -------------------------------------------------------------------

    def route(self, text: Any, foreign_root: bool) -> Route:
        """The class and location of one owner route in this state (``resolve_route``)."""

        return resolve_route(self.s.h, self.s.n, text, declared_repositories(self.s), foreign_root)

    # -- L2d: the publications in project-history order and the reference position (S-10 item 4) -----------------

    def _counts(self, rid: str) -> bool:
        """``rid`` named the PEM subject's publication when admitted: of its mode's kind there, passing, admitted,
        by an actor ``[pem] acceptors`` names (the predicate of ``acceptance`` without "standing", since the
        history of publications holds superseded ones too)."""

        s, named = self.s, self.named
        record = s.record(rid)
        target = record["target"] if isinstance(record["target"], dict) else {}
        kind = PUBLICATION_KIND.get(s.h.mode(s.position_of(rid), named.subject).get("mode"))  # type: ignore[union-attr]
        acceptors = s.policy.pem_acceptors
        return (target.get("subject") == named.subject and record["kind"] == kind  # type: ignore[union-attr]
                and record["outcome"] == PASSING[kind] and self._admitted(rid)
                and (record["actor"] in acceptors or f"class:{record['actor_class']}" in acceptors))

    def _effect(self, rid: str) -> int:
        """Where a publication took effect in project history (S-10 item 4): an ``ACCEPTANCE``'s own position; a
        ``LEGACY_ACCEPTANCE``'s, the earliest admitted position whose view holds the PEM subject at the accepted
        revision (``History.produced``; 0, genesis, when genesis's baseline holds it), never its import's."""

        s = self.s
        record = s.record(rid)
        if record["kind"] == "ACCEPTANCE":
            return s.position_of(rid)
        held = [k for k, _ in s.h.produced(self.named.subject, record["target"].get("rev"), s.n)]  # type: ignore[union-attr]
        return held[0] if held else s.position_of(rid)

    @cached_property
    def publications(self) -> tuple[tuple[str, int, Read | None], ...]:
        """(acceptance, effect position, what it published) for each publication of the PEM subject in admission
        order, re-imports included, through the current one (S-10 item 4); empty with no accepted publication."""

        s, current = self.s, self.acceptance
        if self.named is None or current is None:
            return ()
        cache = s.h.__dict__.setdefault("_pem_publication_reads", {})  # a function of the prefix to the record
        out = []
        last = s.position_of(current)
        kinds = sorted(set(PUBLICATION_KIND.values()))
        for rid in s.of_kind(*kinds):
            if s.position_of(rid) > last or not self._counts(rid):
                continue
            key = (rid, self.named, s.n)  # _located reads productions up to n
            if key not in cache:
                located = self._located(rid)
                cache[key] = self.read(located)[1] if located is not None else None
            out.append((rid, self._effect(rid), cache[key]))
        return tuple(sorted(out, key=lambda p: (s.position_of(p[0]), p[0])))

    def reference(self, entry: str) -> int | None:
        """An entry's reference position (§16.11 (e): "where the publication that first carried the entry's current
        record identity took effect in project history"; S-10 item 4: "Take the publications in project-history
        order, re-imports included"). None when the current publication does not carry it.

        Order: S-10 item 4's text, "Take the publications in project-history order, re-imports included": the
        readable publications in effect order (where each took effect in project history, ``_effect``), ties by
        admission order; the reference is the first of the latest run carrying the current record there. A
        ``LEGACY_ACCEPTANCE``'s effect is not monotone in admission order, so admission order is not this order.

        Reading, disclosed: a publication the reader cannot read or locate has no record identity to compare, so it
        is transparent, neither extending nor ending a run (§16.11 (e) "does not depend on the reader having been
        readable in between"; A10 §7 #7, #19)."""

        publications = self.publications
        if not publications or publications[-1][2] is None or entry not in publications[-1][2].entries:
            return None
        identity = publications[-1][2].entries[entry].identity

        def carries(read: Read) -> bool:
            return entry in read.entries and read.entries[entry].identity == identity

        ordered = sorted(((effect, i, read) for i, (_, effect, read) in enumerate(publications) if read is not None),
                         key=lambda p: (p[0], p[1]))
        first = max(k for k, (_, _, read) in enumerate(ordered) if carries(read))
        while first > 0 and carries(ordered[first - 1][2]):
            first -= 1
        return ordered[first][0]

    # -- L2c: the entries candidates are drawn from (S-10 item 6) ------------------------------------------------

    @cached_property
    def listed(self) -> tuple[Listed, ...] | None:
        """Every entry the reader reads here, the publication's and, with an overlay, the union with the overlay's,
        marked ``CHANGED_IN_OVERLAY``, ``RETIRED_IN_OVERLAY`` or ``NEW_IN_OVERLAY`` (§16.11 (d); S-10 item 6); None
        while the reader is ``UNREADABLE`` (§16.11 (g): no candidate is derived) or derives nothing here."""

        facts = self.facts
        if facts is None or not facts.readable or facts.base is None:
            return None
        base, overlay = facts.base.entries, (facts.candidate.entries if facts.candidate is not None else {})
        # an overlay over a foreign publication stays foreign: candidate content never makes memory non-foreign
        # (§16.11 (a) "every entry is foreign ... until an accepted publication records a declared identity")
        foreign_ = bool(facts.foreign)
        out = []
        for eid, entry in base.items():
            other = overlay.get(eid)
            if other is None or other.identity == entry.identity:
                out.append(Listed(eid, entry, None, None, foreign_, foreign_))
            else:
                mark = RETIRED_IN_OVERLAY if other.state == "RETIRED" else CHANGED_IN_OVERLAY
                out.append(Listed(eid, entry, other, mark, foreign_, foreign_))
        for eid, other in overlay.items():
            if eid not in base:
                out.append(Listed(eid, None, other, NEW_IN_OVERLAY, foreign_, foreign_))
        return tuple(sorted(out, key=lambda e: e.id))

    def tag_matches(self, terms: Any) -> tuple[str, ...]:
        """The entries whose tags equal a term after ``norm`` (§16.11 (d)(4); S-10 item 6): the tag matches before
        any placement or cap, read for ``policy:tag_match`` (C1). Empty while the reader is ``UNREADABLE``."""

        wanted = {norm(t) for t in terms if isinstance(t, str) and norm(t)}
        if not wanted or self.listed is None:
            return ()
        return tuple(e.id for e in self.listed if wanted & {norm(t) for t in e.tags})


# ---------------------------------------------------------------------------------------------------------------
# L2d: owner routes (S-10 item 3; Manual §16.11 (a), (e); A11 §4.9; R15)

RESOLVED, UNRESOLVED, EXTERNAL = "RESOLVED", "UNRESOLVED", "EXTERNAL"


@dataclass(frozen=True)
class Route:
    """One owner route in a state: its class and, when ``RESOLVED``, the governed unit it locates, that unit's
    subject in the located structure, and the bound content: the located unit's revision identity at ``REVISION``
    (its region's bytes with its semantic declarations, the identity ``EQUIVALENCE`` judgments name)."""

    text: str
    cls: str
    unit: str | None = None
    subject: str | None = None
    revision: str | None = None
    located_at: int | None = None  # the admitted position whose structure located it (0: Σ_0)
    content: str | None = None
    detail: str = ""
    within: tuple[str, ...] = ()  # the composites the unit is part of, in the located structure

    def bears_on(self, governing: Any, structure: Any = None) -> bool:
        """The located unit, or a composite it is part of, is in ``governing``: a route to a section binds the
        governing unit that holds it (§16.11 (d)(2); catalogue §1.11 "the unit that owns that region"). The
        composites are read in the located structure and, where the unit is still declared, in ``structure``."""

        if self.cls != RESOLVED:
            return False
        now = structure.ancestors(self.unit) if structure is not None and self.unit in structure.units else ()
        return any(u in governing for u in (self.unit, *self.within, *now))


def locate_unit(view: TreeView, path: str, locator: str | None) -> str | None:
    """``path#locator`` located in ``view`` by catalogue §1.11 (S-10 item 3): with no locator, the innermost unit
    owning the whole file; with one, the innermost unit owning the one region an anchor pair or heading of that name
    spans in the file. None when none or more than one region is named, or no one governed unit owns it. An object
    id resolving through ``defines`` is not read: such a route stays unresolved (fails closed)."""

    if locator is None:
        return whole_owner(view, path)
    entry = view.tree.get(path)
    if entry is None:
        return None
    spans = named_spans(path, entry.data, Span(path, 0, len(entry.data)), locator)
    if len(spans) != 1:
        return None
    return span_owner(view, path, spans[0].start, spans[0].end)


def resolve_route(h: Any, n: int, text: Any, declared: tuple[str, ...], foreign_root: bool) -> Route:
    """S-10 item 3. Every route of a foreign root is ``EXTERNAL``; one whose ``SOURCE`` is no declared repository
    identity (compared exactly) is ``EXTERNAL``; one naming this project resolves iff its ``REVISION`` is contained
    by an admitted head through ``History.ancestry`` (R15: located in the structure of the first position at or
    before ``n`` whose head contains it, ``Σ_0`` when only genesis's does) and ``path#locator`` locates one governed
    unit there; otherwise ``UNRESOLVED``. A route not in the grammar names nothing it could resolve: ``UNRESOLVED``.
    Bytes come only through the caller's ``TreeSource`` (``History.trees``)."""

    text = text if isinstance(text, str) else repr(text)
    if foreign_root:
        return Route(text, EXTERNAL, detail="a foreign root's owner routes are external")
    parsed = analyzers.pem.parse_route(text)
    if parsed is None:
        return Route(text, UNRESOLVED, detail="not a route in the PEM grammar")
    source, revision, path, locator = parsed
    if source not in declared:
        return Route(text, EXTERNAL, detail=f"{source} is no repository identity this ledger declares")
    cache = h.__dict__.setdefault("_pem_routes", {})  # a function of the prefix and the declared list
    key = (text, n, declared)
    if key in cache:
        return cache[key]
    k = contained_at(h, n, revision)
    if k is None:
        found = Route(text, UNRESOLVED, revision=revision,
                      detail="no admitted head contains the revision, or the ancestry is unknown (R15)")
    else:
        try:
            tree = h.trees(revision)
        except (KeyError, ValueError, OSError, RuntimeError):
            tree = None
        view = TreeView(tree, h.view(k).structure, h.manifest_path) if tree is not None else None
        unit = locate_unit(view, path, locator) if view is not None else None
        subject = view.structure.subj(unit) if view is not None and unit is not None else None
        if view is None or unit is None or subject is None:
            found = Route(text, UNRESOLVED, revision=revision, located_at=k,
                          detail=f"{path}{'#' + locator if locator else ''} locates no one governed unit")
        else:
            found = Route(text, RESOLVED, unit, subject, revision, k, view.rev(unit),
                          within=tuple(view.structure.ancestors(unit)))
    cache[key] = found
    return found


# ---------------------------------------------------------------------------------------------------------------
# L2e: evidence-route availability and dependency identities (S-10 item 5; Manual §16.11 (f); R15)

#: The root fields that qualify every entry (S-10 item 5), read from the accepted publication's root: its own
#: ``candidate_overlay`` field is a qualifier, not an overlay (R16).
QUALIFIERS = ("memory_schema_version", "coverage_state", "coverage_basis", "accepted_base", "candidate_overlay")
AVAILABLE, UNAVAILABLE = "AVAILABLE", "UNAVAILABLE"


def evidence_availability(h: Any, n: int, text: Any, declared: tuple[str, ...], foreign_root: bool) -> str | None:
    """One evidence route's availability where this repository's retained objects decide it (S-10 item 5: "a local
    route's ``REVISION:path`` exists or does not"): ``AVAILABLE`` or ``UNAVAILABLE`` for a route naming this project
    whose revision an admitted head contains (R15) and whose tree the caller's ``TreeSource`` reads. ``None``, left
    out of the dependency identity, for an external route (E3: a foreign root's, or another source's) and for one
    whose availability is undecided: not in the grammar, its revision contained by no admitted head or the ancestry
    unknown, or its tree unreadable (R15)."""

    if foreign_root:
        return None
    parsed = analyzers.pem.parse_route(text)
    if parsed is None:
        return None
    source, revision, path, _ = parsed
    if source not in declared:
        return None
    cache = h.__dict__.setdefault("_pem_evidence", {})  # a function of the prefix and the declared list
    key = (text, n, declared)
    if key not in cache:
        found = None
        if contained_at(h, n, revision) is not None:
            try:
                tree = h.trees(revision)
            except (KeyError, ValueError, OSError, RuntimeError):
                tree = None
            if tree is not None:
                found = AVAILABLE if tree.get(path) is not None else UNAVAILABLE
        cache[key] = found
    return cache[key]


def dependency_identity(identity: str, root: dict[str, Any], route_states: Any) -> str:
    """``dep(e) = SHA-256(JCS([record identity, {the root's qualifiers}, sorted route states]))`` (S-10 item 5). A
    root value JSON cannot carry (a YAML date) is carried by its ``repr``, so the digest stays defined and changes
    with it."""

    qualifiers = {k: root.get(k) for k in QUALIFIERS}
    try:
        body = jcs([identity, qualifiers, sorted(route_states)])
    except (TypeError, ValueError):
        body = jcs([identity, {k: repr(v) for k, v in qualifiers.items()}, sorted(route_states)])
    return "sha256:" + hashlib.sha256(body).hexdigest()


# ---------------------------------------------------------------------------------------------------------------
# L2c: the entries, normalization and the candidate paths (S-10 item 6; Manual §16.11 (d), §0.6)

CHANGED_IN_OVERLAY, RETIRED_IN_OVERLAY, NEW_IN_OVERLAY = "CHANGED_IN_OVERLAY", "RETIRED_IN_OVERLAY", "NEW_IN_OVERLAY"
BOUND, OWNER_BOUND, TYPED, TAG = "bound", "owner_bound", "typed", "tag"
PATH_ORDER = {BOUND: 0, OWNER_BOUND: 1, TYPED: 2, TAG: 3, None: 4}
WHOLE_MEMORY = "PEM"  # ``memory.bind = ["PEM"]`` binds every entry (Manual §13.1; S-10 item 6)
_FOLD = re.compile(r"[\W_]+", re.UNICODE)


def norm(text: str) -> str:
    """S-10 item 6: ``casefold(strip(sub([\\W_]+, " ", s)))``, the validator's presentation-only normalization."""

    return _FOLD.sub(" ", text).strip().casefold()


@dataclass(frozen=True)
class Listed:
    """One entry as the reader lists it in a state: its publication version, its overlay version where the overlay
    changes, retires or adds it, and the mark that says which."""

    id: str
    base: Any  # analyzers.pem.Entry, or None for an entry new in the overlay
    overlay: Any  # the overlay's differing version, or None
    mark: str | None
    foreign: bool  # the publication's root is foreign
    overlay_foreign: bool  # the overlay's version: foreign whenever the publication is (§16.11 (a))

    @property
    def shown(self) -> Any:
        """The version a brief shows: the overlay's where it differs (visibly candidate, marked), else the base."""

        return self.overlay if self.overlay is not None else self.base

    @property
    def tags(self) -> tuple[str, ...]:
        """The union of the base's and the overlay's tags (S-10 item 6: ranking reads the union)."""

        out = list(self.base.tags if self.base is not None else ())
        out += [t for t in (self.overlay.tags if self.overlay is not None else ()) if t not in out]
        return tuple(out)


def owner_bound_kind(entry: Any) -> bool:
    """§16.11 (d)(2)'s kinds: an ``AUTHORITY_BOUND`` family, an owner-recorded ``PROPOSED_FOR_PROMOTION`` family (read
    as carrying ``authority_owner``, S-10 §O-3), or a normative notice (one whose owner the reader read)."""

    if entry.kind == "NOTICE":
        return bool(entry.owners)
    return entry.binding == "AUTHORITY_BOUND" or (entry.binding == "PROPOSED_FOR_PROMOTION" and bool(entry.owners))


@dataclass(frozen=True)
class Candidate:
    """One candidate as a brief lists it (§16.11 (c), (d)); ``item`` is the ``HISTORICAL`` item S-10 item 7 fixes."""

    id: str
    kind: str
    state: str
    path: str
    binding_state: str | None  # CURRENT, STALE, REVIEW_REQUIRED; UNRESOLVED or EXTERNAL for its route; None: no route
    record_identity: str
    mark: str | None
    external: bool  # foreign: shown as external evidence
    matched: int  # distinct matched terms, for ranking

    @property
    def item(self) -> dict[str, Any]:
        """``{id, kind, state, path, binding_state, record_identity, mark}`` and nothing else (§16.11 (i); #13)."""

        return {"id": self.id, "kind": self.kind, "state": self.state, "path": self.path,
                "binding_state": self.binding_state, "record_identity": self.record_identity, "mark": self.mark}


@dataclass(frozen=True)
class CandidateSet:
    """The candidates of one task in one state (§16.11 (d)): each path listed apart; typed and tag capped together,
    ``omitted`` counting the rest; ``uncovered`` the owner-bound kinds whose route is not resolved, over which no
    completeness is declared (R15's cost)."""

    bound: tuple[Candidate, ...]
    owner_bound: tuple[Candidate, ...]
    typed: tuple[Candidate, ...]
    tag: tuple[Candidate, ...]
    omitted: int
    cap: int
    uncovered: tuple[tuple[str, str], ...]  # (entry, UNRESOLVED or EXTERNAL)

    @property
    def all(self) -> tuple[Candidate, ...]:
        return self.bound + self.owner_bound + self.typed + self.tag

    @property
    def ids(self) -> tuple[str, ...]:
        return tuple(c.id for c in self.all)

    def to_json(self) -> dict[str, Any]:
        return {"bound": [c.item for c in self.bound], "owner_bound": [c.item for c in self.owner_bound],
                "typed": [c.item for c in self.typed], "tag": [c.item for c in self.tag], "omitted": self.omitted,
                "cap": self.cap, "uncovered": [list(u) for u in self.uncovered]}


# ---------------------------------------------------------------------------------------------------------------
# L2d: reach, binding states and their decisions (S-10 items 4 and 9; Manual §16.11 (e) as amended by A11 §4.13)

CURRENT, STALE, REVIEW_REQUIRED = "CURRENT", "STALE", "REVIEW_REQUIRED"
EQUIVALENCE_CLASSES = frozenset({"EDITORIAL", "REPRESENTATION"})


class Bindings:
    """The S2-dependent PEM derivations of one derived state ``d`` (a ``Support``): reach, binding states, the stale
    bindings' decision positions, what a candidate would make stale, and candidate sets. Validity at earlier
    positions is read through historical views (catalogue §5.8; ``Workflow.historical``), never stored."""

    def __init__(self, d: Any) -> None:
        self.d = d
        self.s = d.s
        self.memory: Memory = d.s.pem

    @staticmethod
    def of(d: Any) -> "Bindings":
        found = d.__dict__.get("_pem_bindings")
        if found is None:
            found = d.__dict__["_pem_bindings"] = Bindings(d)
        return found

    @property
    def facts(self) -> Facts | None:
        return self.memory.facts

    # -- reach (catalogue §4.4) -----------------------------------------------------------------------------

    def reach(self, unit: str, content: str) -> frozenset[str]:
        """``reach(b)``: the bound content and every content reached from it by passing ``EDITORIAL`` or
        ``REPRESENTATION`` ``EQUIVALENCE`` judgments on the owner unit that are current (unvetoed) in this state,
        each hop in its recorded direction ``from`` -> ``to`` (S-10 item 4)."""

        from .state import T

        s = self.s
        edges = []
        for q in s.of_kind("EQUIVALENCE"):
            record = s.record(q)
            target = record["target"] if isinstance(record["target"], dict) else {}
            if target.get("unit") == unit and record["outcome"] == PASSING["EQUIVALENCE"] \
                    and target.get("class") in EQUIVALENCE_CLASSES and self.d.current(q) == T:
                edges.append((target.get("from"), target.get("to")))
        seen, todo = {content}, [content]
        while todo:
            x = todo.pop()
            for a, b in edges:
                if a == x and b not in seen:
                    seen.add(b)
                    todo.append(b)
        return frozenset(seen)

    # -- the owner subject's historical views (catalogue §5.8) ----------------------------------------------------

    def _at(self, k: int, route: Route) -> tuple[str | None, str | None]:
        """(owner content, owner subject) in the admitted view at ``k``; content None where the unit is absent."""

        view = self.s.h.view(k)
        if route.unit in view.structure.units:
            return view.rev(route.unit), view.structure.subj(route.unit)  # type: ignore[arg-type]
        return None, route.subject

    def _valid_at(self, k: int, subject: str | None) -> int:
        """``valid`` of ``subject`` in the admitted state at ``k``; this state's own value at its position."""

        from .state import F
        from .workflow import Workflow

        if subject is None:
            return F
        if k == self.s.n and self.s.frame is None:
            d = self.d
        else:
            d = Workflow.historical(self.s.h, k).d
        if subject not in d.s.view.structure.units:
            return F
        return d.valid(subject)

    def crosses_loss(self, ref: int) -> bool:
        """The interval from ``ref`` crosses a recorded ``LEDGER_LOSS`` boundary (§23.6) at or before this state."""

        return any(ref < b <= self.s.n for b in self.s.h.boundaries)

    def _frame_changes_owner(self, route: Route) -> bool:
        """In a frame: the candidate changes the owner's content, or the owner is valid there only by a prospective
        acceptance (valid in the frame, not in the admitted state at the frame's head)."""

        from .state import T

        s = self.s
        if s.frame is None:
            return False
        admitted = s.h.view(s.n)
        here = s.view.rev(route.unit) if route.unit in s.view.structure.units else None  # type: ignore[arg-type]
        there = admitted.rev(route.unit) if route.unit in admitted.structure.units else None  # type: ignore[arg-type]
        if here != there:
            return True
        subject = s.view.structure.subj(route.unit) if here is not None else route.subject  # type: ignore[arg-type]
        return self._valid_now(subject) == T and self._valid_at(s.n, subject) != T

    def _valid_now(self, subject: str | None) -> int:
        from .state import F

        if subject is None or subject not in self.s.view.structure.units:
            return F
        return self.d.valid(subject)

    def state(self, route: Route, ref: int | None) -> str:
        """The binding state (§16.11 (e) as A11 §4.13 orders it; S-10 item 4): stale if at ``ref`` or a later
        admitted position the owner's subject was valid, not provisionally, at content outside ``reach(b)``;
        else review required on a loss crossing or, in a frame, when the candidate changes the owner's content or
        the owner is valid only prospectively; else current if the subject is valid now, not provisionally, at
        content in ``reach(b)``; else review required. Called on resolved routes; one that is not, or an entry
        no publication carries (``ref`` None), reads review required (never current)."""

        from .state import T

        if route.cls != RESOLVED or ref is None:
            return REVIEW_REQUIRED
        r = self.reach(route.unit, route.content)  # type: ignore[arg-type]
        for k in range(ref, self.s.n + 1):
            content, subject = self._at(k, route)
            if content not in r and self._valid_at(k, subject) == T:
                return STALE
        if self.crosses_loss(ref) or self._frame_changes_owner(route):
            return REVIEW_REQUIRED
        s = self.s
        content = s.view.rev(route.unit) if route.unit in s.view.structure.units else None  # type: ignore[arg-type]
        subject = s.view.structure.subj(route.unit) if content is not None else route.subject  # type: ignore[arg-type]
        return CURRENT if content in r and self._valid_now(subject) == T else REVIEW_REQUIRED

    def changes(self, route: Route, ref: int) -> list[int]:
        """The admitted positions at or after ``ref`` where the owner's subject becomes valid (not provisionally) at
        content outside ``reach(b)`` and different from its previous valid content (S-10 item 9's key): one
        ``pem.stale_binding`` decision each, also while the binding is already stale (#23)."""

        from .state import T

        r = self.reach(route.unit, route.content)  # type: ignore[arg-type]
        out: list[int] = []
        previous: str | None = None
        seen = False  # a valid position has set ``previous``
        for k in range(ref, self.s.n + 1):
            content, subject = self._at(k, route)
            if content in r:
                if seen and previous not in r and self._valid_at(k, subject) == T:
                    previous = content  # back in reach: a later change counts again
                continue
            if seen and content == previous:
                continue
            if self._valid_at(k, subject) == T:
                out.append(k)
                previous, seen = content, True
        return out

    # -- the accepted publication's owner bindings (reverse impact, §16.11 (e)) -------------------------------------

    @cached_property
    def owner_bound(self) -> tuple[tuple[str, Route], ...]:
        """(entry, route) for every owner-bound kind of the accepted publication whose route resolves, whether or not
        any task is open; none from a foreign root (its routes are external)."""

        facts = self.facts
        if facts is None or facts.base is None or facts.foreign:
            return ()
        out = []
        for eid, entry in sorted(facts.base.entries.items()):
            if owner_bound_kind(entry):
                route = self.memory.route(entry.owners[0], False)
                if route.cls == RESOLVED:
                    out.append((eid, route))
        return tuple(out)

    @cached_property
    def states(self) -> dict[str, str]:
        """Entry -> binding state, for the accepted publication's resolved owner bindings."""

        return {eid: self.state(route, self.memory.reference(eid)) for eid, route in self.owner_bound}

    def stale_decisions(self) -> list[tuple[str, str, int]]:
        """(entry, owner unit, position) for each owner change of each stale binding (S-10 item 9)."""

        out = []
        for eid, route in self.owner_bound:
            ref = self.memory.reference(eid)
            if ref is not None and self.states[eid] == STALE:
                out += [(eid, route.unit, k) for k in self.changes(route, ref)]  # type: ignore[misc]
        return out

    def would_stale(self, view: TreeView) -> list[dict[str, Any]]:
        """The resolved owner bindings a candidate tree would make stale (§16.11 (e): "lists it in its review brief
        (§16.5) and in ``impact(diff)``"): its owner content there differs from this state's and lies outside
        ``reach(b)``. Each with its binding state here."""

        s = self.s
        out = []
        for eid, route in self.owner_bound:
            unit = route.unit
            here = s.view.rev(unit) if unit in s.view.structure.units else None  # type: ignore[arg-type]
            there = view.rev(unit) if unit in view.structure.units else None  # type: ignore[arg-type]
            if there != here and there not in self.reach(unit, route.content):  # type: ignore[arg-type]
                out.append({"entry": eid, "owner": unit, "route": route.text, "binding_state": self.states[eid]})
        return out

    # -- dependency identities (§16.11 (f); S-10 item 5; gate-lift L2e) ------------------------------------------

    def route_states(self, listed: Listed) -> tuple[str, ...]:
        """The states the reader derives for one listed entry's routes (S-10 item 5), on the version a brief shows:
        its owner route's binding state as a candidate shows it (``_binding_state``: §4's state for a resolved route,
        review required for an overlay-only resolved route, ``UNRESOLVED`` for a route naming this project that does
        not resolve), external owner routes excluded (E3); and each evidence route's availability where retained
        objects decide it (``evidence_availability``), the rest left out (R15)."""

        shown = listed.shown
        foreign_ = listed.foreign if listed.overlay is None else listed.overlay_foreign
        out = []
        state = self._binding_state(listed)
        if state is not None and state != EXTERNAL:
            carrier = listed.base if listed.base is not None and listed.base.owners else listed.overlay
            out.append(f"owner:{carrier.owners[0]}:{state}")
        declared = declared_repositories(self.s)
        for text in getattr(shown, "evidence", ()):
            found = evidence_availability(self.s.h, self.s.n, text, declared, foreign_)
            if found is not None:
                out.append(f"evidence:{text}:{found}")
        return tuple(sorted(out))

    @cached_property
    def dependencies(self) -> dict[str, str] | None:
        """Entry -> ``dep(e)`` for every entry the reader lists here (the publication's, and with an overlay the union,
        each on the version a brief shows); None while the reader is ``UNREADABLE`` or derives nothing here."""

        facts, listed = self.facts, self.memory.listed
        if listed is None or facts is None or facts.base is None:
            return None
        root = facts.base.root
        return {e.id: dependency_identity(e.shown.identity, root, self.route_states(e)) for e in listed}

    # -- candidates (§16.11 (d); S-10 item 6) -----------------------------------------------------------------------

    def _route_of(self, entry: Any, foreign_root: bool) -> Route | None:
        return self.memory.route(entry.owners[0], foreign_root) if entry.owners else None

    def _binding_state(self, listed: Listed) -> str | None:
        """What a candidate shows: the publication version's binding state where it carries the route; a route only
        the overlay states is candidate content, review required when it resolves (never current); a route that does
        not resolve shows its class; no route, None."""

        base = listed.base
        if base is not None and base.owners:
            route = self._route_of(base, listed.foreign)
            if route.cls != RESOLVED:  # type: ignore[union-attr]
                return route.cls  # type: ignore[union-attr]
            return self.states.get(listed.id) or self.state(route, self.memory.reference(listed.id))  # type: ignore[arg-type]
        other = listed.overlay
        if other is not None and other.owners:
            route = self._route_of(other, listed.overlay_foreign)
            return REVIEW_REQUIRED if route.cls == RESOLVED else route.cls  # type: ignore[union-attr]
        return None

    def _path(self, entry: Any, foreign_root: bool, tags: tuple[str, ...], bind: set[str], governing: set[str],
              terms: set[str]) -> tuple[str | None, int]:
        if WHOLE_MEMORY in bind or entry.id in bind:
            return BOUND, 0
        if not foreign_root and owner_bound_kind(entry):
            route = self._route_of(entry, foreign_root)
            if route is not None and route.bears_on(governing, self.s.view.structure):
                return OWNER_BOUND, 0
        # typed (§16.11 (d)(3)): none under schema 1 (S-10 §O-5)
        hits = terms & {norm(t) for t in tags}
        return (TAG, len(hits)) if hits else (None, 0)

    def candidates(self, bind: Any = (), terms: Any = (), governing: Any = (), cap: int | None = None) -> CandidateSet | None:
        """A task's candidates in this state (§16.11 (d); S-10 item 6): bound (``PEM`` binds every entry, a foreign
        one shown external), owner-bound (not foreign; a resolved route to a unit in ``governing``, the units its
        brief carries as ``GOVERNING``, or to a part of one), typed (none under schema 1) and tag (``norm`` exact equality). Each entry
        on its strongest path only, its state shown, never filtered; with an overlay, an entry is a candidate if
        either version qualifies, on the stronger path, its tag count from the union of tags. Typed and tag are
        capped together by ``(typed before tag, -distinct matched terms, id)``, the first ``cap`` kept; bound and
        owner-bound never. None while the reader is ``UNREADABLE`` or derives nothing (§16.11 (g))."""

        listed = self.memory.listed
        if listed is None:
            return None
        cap = self.s.policy.match_cap if cap is None else cap
        bind_, governing_ = set(bind), set(governing)
        wanted = {norm(t) for t in terms if isinstance(t, str) and norm(t)}
        paths: dict[str, list[Candidate]] = {BOUND: [], OWNER_BOUND: [], TYPED: [], TAG: []}
        ranked = []
        uncovered = []
        for e in listed:
            best: tuple[str | None, int] = (None, 0)
            for version, foreign_root in ((e.base, e.foreign), (e.overlay, e.overlay_foreign)):
                if version is None:
                    continue
                found = self._path(version, foreign_root, e.tags if e.mark else version.tags, bind_, governing_,
                                   wanted)
                if PATH_ORDER[found[0]] < PATH_ORDER[best[0]]:
                    best = found
            path, matched = best
            shown = e.shown
            foreign_shown = e.foreign if e.overlay is None else e.overlay_foreign
            if path not in (BOUND, OWNER_BOUND) and not foreign_shown and owner_bound_kind(shown) and shown.owners:
                cls = self._route_of(shown, foreign_shown).cls  # type: ignore[union-attr]
                if cls != RESOLVED:
                    uncovered.append((e.id, cls))
            if path is None:
                continue
            candidate = Candidate(e.id, shown.kind, shown.state, path, self._binding_state(e), shown.identity, e.mark,
                                  foreign_shown, matched)
            if path in (BOUND, OWNER_BOUND):
                paths[path].append(candidate)
            else:
                ranked.append(((0 if path == TYPED else 1, -matched, e.id), candidate))
        ranked.sort(key=lambda r: r[0])
        for _, candidate in ranked[:cap]:
            paths[candidate.path].append(candidate)
        return CandidateSet(tuple(paths[BOUND]), tuple(paths[OWNER_BOUND]), tuple(paths[TYPED]), tuple(paths[TAG]),
                            max(0, len(ranked) - cap), cap, tuple(uncovered))


__all__ = ["ABSENT", "AVAILABLE", "BOUND", "Bindings", "CAUSES", "CHANGED_IN_OVERLAY", "CONFLICTING_COMPOSITION",
           "CURRENT", "Candidate", "CandidateSet", "EXTERNAL", "Facts", "Listed", "Memory", "NEW_IN_OVERLAY",
           "NO_ACCEPTED_PUBLICATION", "OWNER_BOUND", "PARTIAL_COMPOSITION", "PemRoot", "READABLE", "READER",
           "RESOLVED", "RETIRED_IN_OVERLAY", "REVIEW_REQUIRED", "ROOT_PATH", "Read", "Route", "STALE", "TAG",
           "TYPED", "QUALIFIERS", "UNAVAILABLE", "UNPARSEABLE", "UNREADABLE", "UNRESOLVED", "UNSUPPORTED_SCHEMA",
           "contained_at", "declared_repositories", "dependency_identity", "evidence_availability", "foreign",
           "locate_unit", "norm", "owner_bound_kind", "pem_root", "pem_root_problems", "pinned", "resolve_route",
           "span_owner", "ungoverned_pem_subject", "whole_owner"]
