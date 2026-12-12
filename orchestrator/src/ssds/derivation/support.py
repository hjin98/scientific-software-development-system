"""S2, the support tier: one least fixed point with the support-cycle clamp (catalogue §5.5-§5.6).

Values lie in ``F < P < T``. Derivation instantiates the static support graph
of the state, forces every node of every non-trivial strongly connected
component to ``F`` before evaluating anything, then evaluates the remaining
nodes once, dependencies first. Nodes are ``("current", record)`` and
``("valid", subject)``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import cached_property, lru_cache
from typing import Any

from ssds.content import RESIDUAL_SUFFIX
from ssds.ledger.read import CUTOVER_RULESET, MODE_INHERITANCE_SYSTEMS

from .assessment import Assessments
from .frames import Frame, frame_at, frame_of, frame_state, role_sat, transformation_of
from .judgment import Judgments
from .offer_basis import basis_value, context_lost, judgment_bases
from .outcomes import ADVERSE_CONSULTATION, PASSING, covers
from .realization import basis_problems
from .s0 import nontrivial, strongly_connected
from .state import ACCEPTANCE_KINDS, HUMAN_FLOOR, MACHINERY_FLOOR, F, P, State, T, a19, triple_key

Node = tuple[str, str]

#: Kinds whose currency S2 evaluates (support-tier judgments and observations).
EVALUATED = frozenset(PASSING) | {"TASK_RESULT", "REALIZATION", "CHECK_EXECUTION", "EXTERNAL_CONSULTATION",
                                  "ANALYZER_OUTPUT", "AVAILABILITY", "CUSTODY_ENUMERATION", "INTAKE_CLASSIFICATION",
                                  "RECONSTRUCTION_PROPOSAL", "LINEAGE_ATTESTATION", "NON_AUTHORSHIP_ATTESTATION"}


@dataclass(frozen=True)
class Reliance:
    """Why A21's ``j₀`` joins ``valid(s)`` (catalogue §5.5): the ``prov`` term that holds and, for term (3), the
    counting status records it read, in ledger order."""

    term: int
    records: tuple[str, ...] = ()


class Support:
    """The S2 values of one state."""

    def __init__(self, state: State, judgments: Any = None, assessments: Any = None) -> None:
        self.s = state
        # §5.10 and §6 are the one owners of what base and the evidence term read.
        self.j = judgments or Judgments(state)
        self.a = assessments or Assessments(state, self.j)

    # -- base (S0/S1 constants) ------------------------------------------------------------

    def base(self, rid: str) -> int:
        s = self.s
        if not s.acts(rid) or s.superseded(rid) or s.status1(rid) in ("REVOKED", "BLOCKED") or not s.cont(rid) \
                or not s.tgt(rid) or self.j.vetoed(rid) or self.j.nonind(rid) or self._compromised_consultation(rid):
            return F
        return P if s.status1(rid) == "PROVISIONAL" else T

    def _compromised_consultation(self, rid: str) -> bool:
        """A consultation signed by an issue key declared compromised from a position at or before its admission
        supports nothing (§25.2; Phase G plan §3.7 8c-ii, 8c-i's check N1), as 9i reads an ``AVAILABLE``."""

        record = self.s.record(rid)
        if record["kind"] != "EXTERNAL_CONSULTATION":
            return False
        compromised = self.a.trust.compromised.get(str(record.get("actor", "")).rsplit("@", 1)[-1])
        return compromised is not None and self.s.position_of(rid) >= compromised

    def passing(self, rid: str) -> bool:
        record = self.s.record(rid)
        return PASSING.get(record["kind"]) == record["outcome"]

    # -- the static support graph (§5.6) ----------------------------------------------------

    def equivalences(self, unit: str) -> list[str]:
        return [rid for rid in self.s.of_kind("EQUIVALENCE")
                if self.passing(rid) and self.s.record(rid)["target"]["unit"] == unit]

    def entries(self, rid: str) -> list[dict[str, Any]]:
        """``rid``'s basis entries. A ``REALIZATION`` also has three implicit ones, whatever its submitter wrote
        (§17.4; reading F91): its recorded execution basis (``execution``, class ``CONSUMER:REALIZATION``), whose
        bounding completeness judgments' currency it reads, and ``content`` on each claim of its target (``EXACT``),
        so it supports a claim only while its basis holds and its target is the claim's revision."""

        record = self.s.record(rid)
        entries = list(record["basis"])
        if record["kind"] == "REALIZATION":
            execution = (record.get("fields") or {}).get("execution")
            if isinstance(execution, dict):
                entries.append({"mode": "execution", "target": execution, "class": "CONSUMER:REALIZATION"})
            for claim in (record.get("target") or {}).get("claim") or []:
                if isinstance(claim, dict) and isinstance(claim.get("unit"), str) and isinstance(claim.get("rev"), str):
                    entries.append({"mode": "content", "target": {"unit": claim["unit"], "rev": claim["rev"]},
                                    "class": "EXACT"})
        return entries

    def deps(self, node: Node) -> set[Node]:
        kind, key = node
        out: set[Node] = set()
        if kind == "current":
            for basis in judgment_bases(self.s, self.s.record(key)) or ():
                for rid in basis.certificates & self.s.records.keys():
                    out.update(("current", entry["target"]["record"]) for entry in self.s.record(rid)["basis"]
                               if entry["mode"] == "record" and entry["target"]["record"] in self.s.records)
            for entry in self.entries(key):
                mode, target = entry["mode"], entry["target"]
                if mode in ("content", "validity"):
                    if entry.get("class") != "EXACT":  # no equivalence covers an EXACT entry (§4.1): no edge
                        out.update(("current", q) for q in self.equivalences(target["unit"]))
                    if mode == "validity":
                        subject = self.s.view.structure.subj(target["unit"])
                        if subject:
                            out.add(("valid", subject))
                elif mode == "execution" and not basis_problems(target):
                    for unit_entry in target.get("units", []):
                        out.update(("current", q) for q in self.equivalences(unit_entry["unit"]))
                    bounded = target.get("bounded_by", [])
                    out.update(("current", c) for c in (bounded if isinstance(bounded, list) else [])
                               if c in self.s.records)
                elif mode == "record" and target["record"] in self.s.records:
                    out.add(("current", target["record"]))
            return out
        subject = key
        for rid in self.acceptances(subject) + self.required_judgments(subject):
            out.add(("current", rid))
        if not (self.s.mode(subject) == "LEGACY" and a19(self.s)):  # A19 effect 1: valid(s) reads no LEGACY gate
            for rid in self.gate_decisions(subject):
                out.add(("current", rid))
        out.update(("current", rid) for rid in self.a.support_nodes(subject))
        return out

    @cached_property
    def nodes(self) -> list[Node]:
        out: list[Node] = [("current", rid) for rid, fact in self.s.records.items()
                           if fact.record["kind"] in EVALUATED]
        out += [("valid", u) for u, unit in self.s.view.structure.units.items() if unit.subject]
        return sorted(out)

    @cached_property
    def _solution(self) -> tuple[dict[Node, int], tuple[frozenset[Node], ...]]:
        graph = {node: self.deps(node) for node in self.nodes}
        edges = {(a, b) for a, targets in graph.items() for b in targets if b in graph}
        values: dict[Node, int] = {}
        forced: list[frozenset[Node]] = []
        for component in strongly_connected(graph, edges):  # dependencies are emitted before dependents
            if nontrivial(component, edges):
                forced.append(component)
                values.update((node, F) for node in component)
                continue
            (node,) = component
            values[node] = self._evaluate(node, values.__getitem__)
        return values, tuple(forced)

    def static_deps(self, node: Node) -> set[Node]:
        """§5.6's static support graph (reading F24): the evaluation graph's edges, plus every equivalence judgment
        on a unit an entry names and every acceptance or gate decision naming the subject, whatever its value. An
        acceptance from an ended tenure is left out: it can never count again (§1.6, §19.4)."""

        s = self.s
        out = set(self.deps(node))
        kind, key = node
        if kind == "current":
            for entry in self.entries(key):
                target = entry["target"]
                units = [target.get("unit")] if entry["mode"] in ("content", "validity") else \
                    [u.get("unit") for u in target.get("units", [])] if entry["mode"] == "execution" \
                    and not basis_problems(target) else []
                for unit in units:
                    out.update(("current", q) for q in s.of_kind("EQUIVALENCE") if s.record(q)["target"]["unit"] == unit)
            return out
        tenure = s.tenure(key)
        for rid in s.of_kind(*{k for kinds in ACCEPTANCE_KINDS.values() for k in kinds}, "EXTERNAL_ACCEPTANCE"):
            target = s.record(rid)["target"]
            if target.get("subject") != key:
                continue
            record = s.record(rid)
            pending = record["frame"] != "ADMITTED" and s.enactment(record["frame"]["transformation"]) not in s.integrated
            if tenure is not None and s.position_of(rid) < tenure and not pending \
                    and not self.binds_tenure(rid, key, tenure):
                continue  # an ended tenure's acceptance; one in a pending frame may yet count (check 87e908d)
            out.add(("current", rid))
        out.update(("current", rid) for rid in s.of_kind("GATE_DECISION")
                   if (_triple_of(s.record(rid)["target"]["subject"]) or ("",))[0] == key)
        return out

    @cached_property
    def static_forced(self) -> tuple[frozenset[Node], ...]:
        """The non-trivial components of the static graph: what Admission keeps from appearing or growing
        (§8.3 step 5, ``CYCLE_SUPPORT``). S2's forcing and ``SUPPORT_CYCLE`` read the evaluation graph."""

        graph = {node: self.static_deps(node) for node in self.nodes}
        edges = {(a, b) for a, targets in graph.items() for b in targets if b in graph}
        return tuple(c for c in strongly_connected(graph, edges) if nontrivial(c, edges))

    def grows_a_cycle(self, before: Support) -> bool:
        """§8.3 step 5 (reading F24): this state's static graph has a non-trivial component that is no subset of
        one ``before`` has, so a cycle appears or one grows. A cycle absorbed content made, in both, is neither."""

        return any(not any(component <= c for c in before.static_forced) for component in self.static_forced)

    @property
    def values(self) -> dict[Node, int]:
        return self._solution[0]

    @property
    def forced(self) -> tuple[frozenset[Node], ...]:
        """Every non-trivial support component, forced to F (§5.6); each is an S3 finding."""

        return self._solution[1]

    def current(self, rid: str) -> int:
        return self.values.get(("current", rid), F)

    def source_value(self, rid: str) -> int:
        """Read a source record's base and premises against the established S2 solution.

        A14's HUMAN_DECISION ANSWER has no S2 node: ordinary notifications do
        not support subject validity. Its new S3 permission still requires the
        same base/current-premise calculation. Reuse that calculation here,
        without adding a node, equation, gap dependency or historical effect.
        """
        if self.s.record(rid)['kind'] != 'HUMAN_DECISION':
            return self.current(rid)
        return self._evaluate(('current', rid), lambda node: self.values.get(node, F))

    def valid(self, subject: str) -> int:
        """``valid(s)``; a part routes to its subject."""

        owner = self.s.view.structure.subj(subject)
        return self.values.get(("valid", owner), F) if owner else F

    # -- evaluation of one node --------------------------------------------------------------

    def _evaluate(self, node: Node, value: Callable[[Node], int]) -> int:
        kind, key = node
        if kind == "current":
            result = self.base(key)
            if result != F:
                result = min(result, self.offer_currency(self.s.record(key), value))
            for entry in self.entries(key):
                if result == F:
                    break
                result = min(result, self.sat(entry, value, key))
            return result
        return self._valid(key, value)

    def sat(self, entry: dict[str, Any], value: Callable[[Node], int], rid: str | None = None,
            frame: Frame | None = None) -> int:
        """``sat(e)`` for basis entry ``e`` of record ``rid``, whose frame gives a content entry's role; ``frame``
        stands for it when the record is no node here (Admission's step 6, reading F26)."""

        mode, target, cls = entry["mode"], entry["target"], entry["class"]
        if mode == "identity":
            return T
        if mode == "standing":
            return self.base(target["record"]) if target["record"] in self.s.records else F
        if mode == "record":
            return value(("current", target["record"])) if target["record"] in self.s.records else F
        if mode in ("content", "validity"):
            content = self.content(target["unit"], target["rev"], cls, value)
            frame = frame if frame is not None else self.frame_of(rid)
            if frame is not None and mode == "content":
                # in a frame of the record's own enactment: any frame of it, X's or a rebase's (F33; L4b)
                in_frame = self.s.frame is not None and (self.s.frame.x.id == frame.x.id or (
                    frame.enactment is not None and self.s.frame.enactment == frame.enactment))
                content = role_sat(frame, target["unit"], target["rev"], in_frame, content)
            if mode == "content" or content == F:
                return content
            subject = self.s.view.structure.subj(target["unit"])
            return min(content, value(("valid", subject))) if subject else F
        if mode == "execution":
            frame = frame if frame is not None else self.frame_of(rid)
            return self.execution(target, value, frame)
        return F

    def stale_entries(self, record: dict[str, Any], frame: Frame | None = None) -> list[int]:
        """Catalogue §8.3 step 6 (readings F10, F26): the positions of ``record``'s basis entries that are not
        satisfied (value ``F``) in this state, read entry by entry from its values. ``record`` is no node here, so
        a record or subject it alone would make current counts as ``F``, and ``frame`` gives its entries' roles."""

        def value(node: Node) -> int:
            return self.values.get(node, F)

        return [i for i, entry in enumerate(record.get("basis") or []) if self.sat(entry, value, None, frame) == F]

    def judgment_lost(self, record: dict[str, Any], frame: Frame | None = None) -> bool:
        """A judgment no longer current in this frame for good, as the lost-review routes read it: a basis entry fails
        in its role (§8.3 step 6) or its named-offer context moved (SD-207)."""

        return bool(self.stale_entries(record, frame)) or context_lost(self, record)

    def offer_currency(self, record: dict, value: Callable[[Node], int] | None = None) -> int:
        bases = judgment_bases(self.s, record)
        if not bases:
            return F if bases is None else T
        if value is None:
            value = lambda node: self.values.get(node, F)
        return basis_value(self, bases, self.s.view, value)

    @lru_cache(maxsize=None)  # noqa: B019
    def frame_support(self, transformation: str) -> Support | None:
        """The values of ``D_n[X]`` at this head (``frame_state``), or ``None`` when ``X`` is unknown here or its
        frame does not exist."""

        framed = frame_state(self.s.h, self.s.n, transformation, self.s)
        return Support(framed) if framed is not None else None

    def transformation_frame(self, transformation: str) -> Frame | None:
        """The frame ``X``'s records' roles are computed in at this head: fixed at ``k - 1`` once ``X`` is
        integrated (reading F17)."""

        return self._frames(transformation)

    def frame_of(self, rid: str | None) -> Frame | None:
        """The frame a frame record's roles are computed in (§7.3)."""

        if rid is None or self.s.record(rid)["frame"] == "ADMITTED":
            return None
        transformation = self.s.record(rid)["frame"]["transformation"]
        if self.s.frame is not None and self.s.frame.x.id == transformation:
            return self.s.frame
        return self._frames(transformation)

    @lru_cache(maxsize=None)  # noqa: B019
    def _frames(self, transformation: str) -> Frame | None:
        x = transformation_of(self.s, transformation)
        return frame_of(self.s, x) if x else None  # reading F17

    def content(self, unit: str, rev: str, cls: str, value: Callable[[Node], int]) -> int:
        """``sat(content (u, r, k))``: the current revision, or the widest current equivalence path (§4.4)."""

        if unit not in self.s.view.structure.units:
            return F
        current = self.s.cur(unit)
        if current == rev:
            return T
        if cls == "PLAN_CONTROL" and self.s.plans.tightens_to_current(unit, rev):
            return T  # the one rule-defined coverage order: control tightening (§4.4, §13.4)
        best = {rev: T}
        frontier = [rev]
        while frontier:  # widest (max-min) path, visiting no revision twice along a path
            source = frontier.pop()
            for q in self.equivalences(unit):
                target = self.s.record(q)["target"]
                if target["from"] != source or not covers(target["class"], cls):
                    continue
                width = min(best[source], value(("current", q)))
                if width > best.get(target["to"], F):
                    best[target["to"]] = width
                    frontier.append(target["to"])
        return best.get(current, F)

    def execution(self, basis: dict[str, Any], value: Callable[[Node], int], frame: Frame | None = None) -> int:
        """``sat(execution E)`` (§4.1): re-resolve each recorded term; reads and widened entries by identity. A unit
        entry whose terms moved falls back to its content, by its role when the record is a frame's (§7.3, the
        integration design I7; gate-lift plan §4.7, R59), as a ``content`` entry does."""

        def content_sat(unit: str, rev: str) -> int:
            ordinary = self.content(unit, rev, "CONSUMER:REALIZATION", value)
            if frame is None:
                return ordinary
            in_frame = self.s.frame is not None and (self.s.frame.x.id == frame.x.id or (
                frame.enactment is not None and self.s.frame.enactment == frame.enactment))
            return role_sat(frame, unit, rev, in_frame, ordinary)

        return self.a.execution_current(basis, content_sat, value)

    # -- validity (§5.5) ----------------------------------------------------------------------

    def acceptances(self, subject: str) -> list[str]:
        """``ACC(s)``: passing acceptances of the mode on exactly the current triple, within the tenure."""

        s = self.s
        if subject not in s.view.structure.units:
            return []
        candidates = s.of_kind(*s.acceptance_kinds(subject))
        if not candidates:
            return []
        scope_id, rev = s.view.scope_id(subject), s.cur(subject)
        out = []
        for rid in candidates:
            record = s.record(rid)
            target = record["target"]
            if not self.passing(rid) or (target["subject"], target["scope_id"], target["rev"]) != (subject, scope_id, rev):
                continue
            if not self.counts_for_tenure(rid, subject):
                continue
            if self.qualified(record, s.view.structure.domain(subject)):
                out.append(rid)
        return out

    def counts_for_tenure(self, rid: str, subject: str) -> bool:
        """``ACC``'s tenure term (§1.6, §7.6): in a /4 prospective frame tenure, the pure prospective filter (own
        enactment, same structure, SD-254); otherwise admitted within the current tenure or bound to it."""

        s = self.s
        if s.prospective_tenure(subject):
            return self._prospective_candidate(s, rid, subject)
        tenure = s.tenure(subject)
        return not ((tenure is None or s.position_of(rid) < tenure) and not self.binds_tenure(rid, subject, tenure))

    def binds_tenure(self, rid: str, subject: str, tenure: int | None) -> bool:
        """``bind(j) = τ(s)`` for a prospective acceptance made in a frame (§7.6).

        ``j`` counts for the tenure an integration ``k`` starts iff ``k`` integrates
        ``j``'s own enactment with the same proposed structure, ``j``'s basis
        holds in ``D_{k-1}[Y]``, and ``j`` has counted for no earlier tenure. ``Y`` is
        what ``k`` integrates: ``X`` itself, or its rebase ``X'``, declared before ``k``
        or read back from ``k``'s own entry (the integration design I5, I8; R97).
        """

        s = self.s
        record = s.record(rid)
        if record["frame"] == "ADMITTED" or tenure is None:
            return False
        made_in = record["frame"]["transformation"]
        x0 = transformation_of(s, made_in)
        enactment = s.enactment(made_in)
        if x0 is None or enactment is None:
            return False
        delta0 = frame_at(s.h, s.position_of(rid), x0, enactment).structure_delta
        for k in sorted(p for p in s.h.integrations if s.position_of(rid) < p <= s.n):
            integration = s.h.integrations[k]
            if not integration.transformation or s.enactment(integration.transformation) != enactment:
                continue
            # the transformation k integrates is resolved from what is known at k, where a merge-branch X' first read
            # back from k's own entry is registered (R97), and its frame is built at k - 1, the head it merged onto:
            # nothing later than k is read, and State(k - 1) itself never sees the rebase (the review of 58079dcd, K1)
            y = transformation_of(State(s.h, k), integration.transformation)
            frame = frame_state(s.h, k - 1, y.id, State(s.h, k - 1), transformation=y) if y is not None else None
            if frame is None or frame.frame.structure_delta != delta0:
                continue
            if State(s.h, k).tenure(subject) != k:
                continue
            if Support(frame).current(rid) == 0:
                continue
            system = s.h.ruleset(k - 1)["system"]
            if system in MODE_INHERITANCE_SYSTEMS and not (
                    system == CUTOVER_RULESET and record["kind"] == "ACCEPTANCE" and native_continuation(frame.frame, subject)):
                # L8i's promotion proof binds what promotes, restores or cuts over (§19.4, §19.5). On /4 a native
                # ACCEPTANCE of a subject that stays NATIVE across k, its tenure restarting only because its scope or
                # kind changed (a residual S after a unit leaves it), has no such proof to give: §7.6 alone binds it
                # (7b-iii-R5; review of cf56e0a6, B1). Any other kind, a legacy import included, keeps the filter
                # (7b-iii T18: T's import is fresh after k). /2 and /3 keep their frozen rule (7a-R1, SD-229).
                from .enactment import enactment_preflight

                earlier = Support(State(s.h, k - 1))
                if not any(proof.subject == subject and proof.acceptance == rid
                           for proof in enactment_preflight(earlier, frame.frame)):
                    continue
            return k == tenure  # the first such admission is bind(j)
        return False

    def prospectively_accepted(self, transformation: str, subject: str) -> bool:
        """§7.6's enactment condition before the integrating admission: some prospective acceptance would count
        for the tenure that integrating ``X`` starts for ``subject``. That is, a passing ``ACCEPTANCE`` made in a
        frame of ``X``'s own enactment, with the same proposed structure, naming ``subject``'s triple in
        ``D_n[X]``, current there (its basis holding, acting, independent), and counted for no earlier tenure
        (``X``'s enactment has integrated nothing). ``binds_tenure``'s conditions 1-4, read at the head that
        the integration would follow (Phase F 4c-iii)."""

        s = self.s
        enactment = s.enactment(transformation)
        if enactment is None or enactment in s.integrated:
            return False
        framed = frame_state(s.h, s.n, transformation, s)
        if framed is None:
            return False
        return any(self.prospective_witnesses(framed, subject))

    def _prospective_candidate(self, framed: State, rid: str, subject: str) -> bool:
        """The pure §7.6 identity/structure/first-enactment filter, before currency evaluation, and SD-254's
        exclusion of an own acceptance used in a native frame of an earlier tenure from a cutover."""

        s = self.s
        enactment = framed.frame.enactment
        if enactment is None or enactment in s.integrated:
            return False
        record = s.record(rid)
        if record["frame"] == "ADMITTED":
            return False
        made_in = record["frame"]["transformation"]
        x0 = transformation_of(s, made_in)
        return (x0 is not None and s.enactment(made_in) == enactment
                and frame_at(s.h, s.position_of(rid), x0, enactment).structure_delta == framed.frame.structure_delta
                and not self.earlier_native_tenure(framed, rid, subject))

    def earlier_native_tenure(self, framed: State, rid: str, subject: str) -> bool:
        """SD-254 (C-7b-iv-3, 7b-iv-R2): for the cutover of ``subject`` that this frame's enactment carries, an own
        acceptance admitted while the subject's actual mode was NATIVE, in a tenure earlier than its held tenure, is
        not a condition-3 witness, even though its unintegrated enactment never bound it. Read on the prefix it was
        admitted against (position - 1) and the held prefix; nothing is deleted or rebound, and its other frame uses
        (a frame that does not cut ``subject`` over) are unchanged. This is a restriction catalogue §7.6 rule 4 does
        not state (SD-254; L10). An earlier-tenure frame use in a non-native mode is outside the decided case (RQ-3).
        Applied in the candidate filter, before any witness is selected, so a later eligible acceptance still wins."""

        s = self.s
        if subject not in framed.frame.cutovers:
            return False
        admitted = s.position_of(rid) - 1
        if s.h.mode(admitted, subject).get("mode") != "NATIVE":
            return False
        then, held = State(s.h, admitted).tenure(subject), s.tenure(subject)
        return then is not None and held is not None and then < held

    def prospective_witnesses(self, framed: State, subject: str) -> Iterator[str]:
        """Current prospective judgments for the exact triple and structure of this frame."""

        s = self.s
        enactment = framed.frame.enactment
        if enactment is None or enactment in s.integrated:
            return
        triple = {"subject": subject, "scope_id": framed.view.scope_id(subject), "rev": framed.cur(subject)} \
            if subject in framed.view.structure.units else None
        support = Support(framed)
        for rid in s.of_kind("ACCEPTANCE"):
            record = s.record(rid)
            if record["frame"] == "ADMITTED" or record["outcome"] != "PASS" or record["target"] != triple:
                continue
            if not self._prospective_candidate(framed, rid, subject):
                continue
            if support.current(rid) != 0:
                yield rid

    def qualified(self, record: dict[str, Any], domain: str | None) -> bool:
        kind = record["kind"]
        if (kind in HUMAN_FLOOR or (kind == "ACCEPTANCE" and domain in ("D1", "D2"))) and record["actor_class"] != "HUMAN":
            return False
        if kind in MACHINERY_FLOOR and record["actor_class"] != "MACHINERY":
            return False  # an observation is machinery's (§3.4, §17.5; F98)
        if kind == "LEGACY_ACCEPTANCE":
            return True
        acceptors = self.s.policy.get(domain, "acceptors", None)
        if kind == "ACCEPTANCE" and domain == "plan" and acceptors is None \
                and self.s.h.ruleset(self.s.n)["system"] == CUTOVER_RULESET:
            return False  # SD-273 (C77 B; closes F1b): an absent [domains.plan] acceptors list designates no one
        if acceptors is None or kind != "ACCEPTANCE":
            return True
        return record["actor"] in acceptors or f"class:{record['actor_class']}" in acceptors

    def required_judgments(self, subject: str) -> list[str]:
        kinds = self.s.policy.get(self.s.view.structure.domain(subject), "required_judgments")
        candidates = self.s.of_kind(*kinds)
        if not candidates:
            return []
        triple = self.s.subject_triple(subject)
        return [rid for rid in candidates if self.passing(rid)
                and _triple_of(self.s.record(rid)["target"]) == triple]

    def gate_decisions(self, subject: str) -> list[str]:
        candidates = self.s.of_kind("GATE_DECISION")
        if not candidates:
            return []
        triple = self.s.subject_triple(subject)
        return [rid for rid in candidates if self.passing(rid)
                and _triple_of(self.s.record(rid)["target"]["subject"]) == triple]

    def gterm(self, subject: str, gate: str, value: Callable[[Node], int]) -> int:
        """The gate term: the minimum over every eligible decision, ``F`` when none is eligible (§5.5)."""

        eligible = self.eligible_gate_decisions(subject, gate)
        if not eligible:
            return F
        return min(min(value(("current", rid)), P if self.s.record(rid)["fields"]["qualification"] == "QUALIFIED" else T)
                   for rid in eligible)

    def eligible_gate_decisions(self, subject: str, gate: str) -> list[str]:
        """``elig``: the passing gate decisions on the subject's current triple that may count for ``gate`` (§5.5)."""

        holders = self.s.policy.get(self.s.view.structure.domain(subject), "gate_holders", None)
        if self.s.h.ruleset(self.s.n)["system"] == CUTOVER_RULESET and holders is None:
            holders = ()  # S-34 / SD-259: no designated holder, no permission; preserve /1-/3.
        # For a NATIVE D1/D2 subject the gate obligation G derives carries its run rid_G(s) (§5.5 elig, §10.2):
        # a new run's gate decides afresh, so a decision of an earlier run is not eligible in it.
        by_run = self.s.mode(subject) == "NATIVE" and self.s.view.structure.kind(subject) in ("D1", "D2")
        run = self.s.runs.rid(subject) if by_run else None
        eligible = [rid for rid in self.gate_decisions(subject)
                    if self.s.record(rid)["target"]["gate"] == gate and self.s.acts(rid) and not self.s.superseded(rid)
                    and self.s.record(rid)["actor_class"] == "HUMAN"
                    and (holders is None or self.s.record(rid)["actor"] in holders)
                    and (not by_run or self.s.runs.named(rid, subject) == run)]
        return eligible

    def ok(self, subject: str) -> bool:
        """Well-formed, outside ``aff(Q_n)``, and no unit of it under a standing ``QUARANTINE`` (catalogue §5.5)."""

        return self.s.s0.well_formed(subject) and subject not in self.s.s0.affected_subjects \
            and not self.quarantines(subject)

    @cached_property
    def standing_quarantine_paths(self) -> dict[str, frozenset[str]]:
        """Paths named by acting, standing adverse QUARANTINE dispositions (§18.4, §5.10(d))."""

        s, out = self.s, {}
        for rid in s.of_kind("INTAKE_DISPOSITION"):
            record = s.record(rid)
            if record["outcome"] != "QUARANTINE" or not s.acts(rid) or not self.j.stands_adverse(rid):
                continue
            for path in record["fields"]["paths"]:
                out.setdefault(path, set()).add(rid)
        return {owner: frozenset(rids) for owner, rids in out.items()}

    @cached_property
    def _quarantined_owners(self) -> dict[str, frozenset[str]]:
        """Innermost owners of the standing QUARANTINE paths on the state's own tree."""

        out: dict[str, set[str]] = {}
        for path, records in self.standing_quarantine_paths.items():
            for segment in self.s.view.ownership.get(path, ()):
                out.setdefault(segment.owner, set()).update(records)
        return {owner: frozenset(rids) for owner, rids in out.items()}

    def quarantines(self, subject: str) -> tuple[str, ...]:
        """The standing ``QUARANTINE`` dispositions some unit of ``subject`` (it, its parts, their residuals) is
        under."""

        if not self._quarantined_owners:
            return ()
        structure = self.s.view.structure
        units = {u for u in structure.units if u == subject or structure.is_member_of(u, subject)}
        owners = units | {u + RESIDUAL_SUFFIX for u in units}
        return tuple(sorted({rid for owner in owners for rid in self._quarantined_owners.get(owner, ())}))

    def reliance(self, subject: str) -> Reliance | None:
        """A21 (catalogue §5.5): the ``prov(s)`` term under which ``j₀`` joins ``valid(s)``'s disjunction, or ``None``.

        ``None`` unless A21 is in force (A19's activation, ``a19``), no member of ``ACC(s)`` acts (§5.2), and one term
        holds. The terms partition subjects by kind first, then mode: kind or mode ``UNCLASSIFIED``, none; kind
        ``EXTERNAL``, term (2), unless an acting, unsuperseded consultation of its current triple has an adverse
        outcome (any one, SD-313); mode ``LEGACY``, term (1); mode ``NATIVE`` or ``UNGOVERNED``, term (3), a
        reconstructed ancestor (``reconstruction.ancestor_records``); any other mode, none. Every input is an S0/S1
        fact or an earlier integration's derivation, so this is an S2 constant, memoized per subject and never read
        inside a value; the static support graph is unchanged (§5.6)."""

        cache = self.__dict__.setdefault("_reliances", {})
        if subject not in cache:
            cache[subject] = self._prov(subject)
        return cache[subject]

    def _prov(self, subject: str) -> Reliance | None:
        s = self.s
        if not a19(s) or subject not in s.view.structure.units \
                or any(s.acts(rid) for rid in self.acceptances(subject)):
            return None
        kind, mode = s.view.structure.kind(subject), s.mode(subject)
        if kind == "UNCLASSIFIED" or mode == "UNCLASSIFIED":
            return None
        if kind == "EXTERNAL":
            triple = dict(zip(("subject", "scope_id", "rev"), s.subject_triple(subject)))
            adverse = any(s.record(rid)["outcome"] in ADVERSE_CONSULTATION and s.record(rid)["target"] == triple
                          and s.acts(rid) and not s.superseded(rid) for rid in s.of_kind("EXTERNAL_CONSULTATION"))
            return None if adverse else Reliance(2)
        if mode == "LEGACY":
            return Reliance(1)
        if mode in ("NATIVE", "UNGOVERNED"):
            from .reconstruction import ancestor_records  # reconstruction imports Support at module level

            records = ancestor_records(self, subject)
            return Reliance(3, records) if records is not None else None
        return None

    def _valid(self, subject: str, value: Callable[[Node], int]) -> int:
        s = self.s
        acceptances = self.acceptances(subject)
        # A21 (catalogue §5.5): when no member of ACC(s) acts and prov(s) holds, one more member j0 with current P
        # joins the disjunction. When a member acts, j0 is absent and this is the ordinary equation, unchanged.
        reliance = None if any(s.acts(rid) for rid in acceptances) else self.reliance(subject)
        if not acceptances and reliance is None:
            return F  # best is F without an acceptance, independent of the other conjuncts (§5.5)
        triple = self.s.subject_triple(subject)
        status = s.status1(triple_key(*triple))
        result = F if status in ("REVOKED", "BLOCKED") else (P if status == "PROVISIONAL" else T)
        if result == F or not self.ok(subject):
            return F
        best = max((term for _, term in self._terms(subject, acceptances, reliance, value)), default=F)
        return min(result, best, self.a.qual(subject, value, self.base, self.j.nonind))

    def _terms(self, subject: str, acceptances: list[str], reliance: Reliance | None,
               value: Callable[[Node], int]) -> list[tuple[str | None, int]]:
        """The disjunction of ``valid(s)`` (catalogue §5.5): each member of ``ACC(s)`` with its term's value, and
        A21's ``j₀`` as ``None`` when ``reliance`` is set. ``_valid`` takes their maximum; ``carrying_members``
        reads which of them carry a ``P``."""

        s = self.s
        domain = s.view.structure.domain(subject)
        # A19 effect 1 (catalogue §5.5): in valid(s) only, a LEGACY subject's required human gates are empty; its
        # exact-triple, current-tenure LEGACY_ACCEPTANCE (ACC) and every other factor are unchanged.
        gates = () if s.mode(subject) == "LEGACY" and a19(s) else s.policy.get(domain, "gates")
        members: list[tuple[str | None, int, Any]] = [(rid, value(("current", rid)), gates) for rid in acceptances]
        if reliance is not None:  # j0: kinds and evidence bind; gates by A19's mode rule, empty under term (3) (R-5)
            members.append((None, P, () if reliance.term == 3 else gates))
        out: list[tuple[str | None, int]] = []
        for rid, term, member_gates in members:
            for kind in s.policy.get(domain, "required_judgments"):
                term = min(term, max([value(("current", q)) for q in self.required_judgments(subject)
                                      if s.record(q)["kind"] == kind] or [F]))
            for gate in member_gates:
                term = min(term, self.gterm(subject, gate, value))
            for obligation in s.evidence.required(subject):
                term = min(term, self.a.ev(subject, obligation, value, self.base, self.j.nonind))
            out.append((rid, term))
        return out

    # -- A21's attribution (A-8; SD-313's inspectability default) ------------------------------------

    def carrying_members(self, subject: str) -> list[str]:
        """The members of ``ACC(subject)`` whose own currency carries ``valid(subject) == P`` at this state's
        values: no term of the disjunction reaches ``T``, the member's term is ``P``, and its currency is ``P``. A
        member that does not act, is superseded or is otherwise not current has currency ``F`` and never carries; a
        member that is ``T`` while its term is ``P`` carries through no basis entry. Empty unless
        ``valid(subject) == P``. In ``acceptances``' order."""

        if self.valid(subject) != P:
            return []
        owner = self.s.view.structure.subj(subject)
        acceptances = self.acceptances(owner)
        reliance = None if any(self.s.acts(rid) for rid in acceptances) else self.reliance(owner)

        def value(node: Node) -> int:
            return self.values.get(node, F)

        terms = self._terms(owner, acceptances, reliance, value)
        if max((term for _, term in terms), default=F) != P:
            return []  # a term at T: valid's P comes from outside the disjunction
        return [rid for rid, term in terms if rid is not None and term == P and value(("current", rid)) == P]

    def carrying_premises(self, rid: str) -> list[Node]:
        """The premises through which ``current(rid) == P`` is carried by its basis (§5.5's ``sat``): a ``validity``
        entry whose subject is ``P``, as ``("valid", subject)``, and a ``record`` entry whose record is ``P``, as
        ``("current", record)``, each only where the entry's own ``sat`` is ``P``. Empty unless ``current(rid) == P``.
        Content hops, execution and standing entries read no subject's validity and are not followed."""

        if self.current(rid) != P:
            return []

        def value(node: Node) -> int:
            return self.values.get(node, F)

        out: list[Node] = []
        for entry in self.entries(rid):
            mode, target = entry["mode"], entry["target"]
            if mode not in ("validity", "record") or self.sat(entry, value, rid) != P:
                continue
            if mode == "record":
                out.append(("current", target["record"]))
                continue
            subject = self.s.view.structure.subj(target["unit"])
            if subject is not None and value(("valid", subject)) == P:
                out.append(("valid", subject))
        return out


def _triple_of(target: dict[str, Any]) -> tuple[str, str, str] | None:
    if isinstance(target, dict) and {"subject", "scope_id", "rev"} <= set(target):
        return target["subject"], target["scope_id"], target["rev"]
    return None


def native_continuation(frame: Frame, subject: str) -> bool:
    """``subject`` is effective and NATIVE in ``frame``'s held structure and stays an effective subject in the same
    full mode in its proposed one, and integrating it neither promotes, restores nor cuts it over, nor makes it a
    native unit-cutover destination (``starts_tenure`` is false): its tenure restarts only because its scope or kind
    changes. L8i's promotion proof has no premise for such a subject; §7.6's conditions alone decide whether its
    prospective acceptance counts (7b-iii-R5: a residual native S's ordinary native acceptance)."""

    from .modes import mode_key

    held, proposed = frame.head_view.structure.units.get(subject), frame.structure.units.get(subject)
    mode = frame.h.mode(frame.n, subject)
    return (held is not None and held.subject and proposed is not None and proposed.subject
            and mode.get("mode") == "NATIVE" and not frame.starts_tenure(subject)
            and mode_key(frame.mode_spec(subject)) == mode_key(mode))
