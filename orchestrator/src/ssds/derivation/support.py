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
from .review_coverage import ReviewCoverage
from .s0 import nontrivial, strongly_connected
from .state import ACCEPTANCE_KINDS, HUMAN_FLOOR, MACHINERY_FLOOR, F, P, State, T, a19, triple_key

Node = tuple[str, str]

#: The step budget of A-8's exact searches for equivalence hops on a path that visits no revision twice, on hop
#: graphs with an interior cycle (``simple_path_hops``; detailing §11 item 16, SC-A8-CYC), **per query**: one
#: ``SearchBudget`` is shared by every search of one A-8 attribution (``queries._provisional_reliance``, so one
#: ``blocked`` evaluation). A step is one hop examined, by the depth-first search or by a reachability test, and a
#: query never spends more than this many. It is sized so that a query spends well under a second on searching: the
#: build measured about 0.32 µs a step (CPython 3.13, ``fibonacci_graph`` in ``test_a21_walk_bounds``), so the whole
#: budget is about 0.07 s; random graphs of up to 20 hops never came near it, and the adversarial graph ``BudgetStop``
#: admits needs more than five times the budget to decide. The value decides whether the marker line appears, so it
#: shapes signed gate cores. SD-315 (item 163) fixes it, with the two-pass rule, as SC-A8-CYC's answer: a change
#: needs its owner and a derivation-version change.
EQUIVALENCE_STEP_BUDGET = 200_000

#: The node kind ``Support.carrying_equivalences`` appends, as ``(BUDGET_STOP, unit)``, when its search stopped at the
#: step budget with an asked pair no found path certified (revision 3m): the hops named are certified, and some other
#: hop at ``P`` may carry too (``queries.blocked``'s marker).
BUDGET_STOP = "equivalence-budget-stop"


class SearchBudget:
    """One query's step budget for A-8's equivalence searches (``EQUIVALENCE_STEP_BUDGET``), shared by every
    ``carrying_equivalences`` call of that query, with a memo per ``(unit, rev, cls)``. A query reads one ``Support``'s
    solved values throughout, so a memoized result is the result a repeated call would give, and the walk's order is
    fixed, so which search spends which steps is the same on every evaluation of the same history. Never shared
    between queries: a budget left over from an earlier query would make a later query's lines depend on what was
    asked before it (a gate core rebuilt by Admission would then differ from the one shown)."""

    def __init__(self, steps: int = EQUIVALENCE_STEP_BUDGET) -> None:
        self.left = steps
        self.spent = 0
        self.memo: dict[tuple[str, str, str], list[tuple[str, str]]] = {}

    def charge(self, steps: int) -> None:
        self.left -= steps
        self.spent += steps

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
        self.review_coverage = ReviewCoverage(self.j)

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
            if result != F and self.review_coverage.missing(key):
                return F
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
        in its role (§8.3 step 6), its named-offer context moved (SD-207), or its judged-content coverage fails
        (SD-330)."""

        rid = record.get("id")
        return bool(self.stale_entries(record, frame)) or context_lost(self, record) or (
            rid in self.s.records and bool(self.review_coverage.missing(rid))
        )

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

    def execution(self, basis: dict[str, Any], value: Callable[[Node], int], frame: Frame | None = None,
                  trace: list[Node] | None = None, budget: SearchBudget | None = None) -> int:
        """``sat(execution E)`` (§4.1): re-resolve each recorded term; reads and widened entries by identity. A unit
        entry whose terms moved falls back to its content, by its role when the record is a frame's (§7.3, the
        integration design I7; gate-lift plan §4.7, R59), as a ``content`` entry does.

        ``trace`` (A-8 only): every read that returns ``P`` is appended, a moved unit's content as the equivalence
        judgments carrying it (``carrying_equivalences``, under the query's ``budget``) and a bounding judgment as its
        node. The value is unchanged;
        ``execution_current`` is a minimum, so when the result is ``P`` each read at ``P`` carries it."""

        def content_sat(unit: str, rev: str) -> int:
            ordinary = self.content(unit, rev, "CONSUMER:REALIZATION", value)
            result = ordinary
            if frame is not None:
                in_frame = self.s.frame is not None and (self.s.frame.x.id == frame.x.id or (
                    frame.enactment is not None and self.s.frame.enactment == frame.enactment))
                result = role_sat(frame, unit, rev, in_frame, ordinary)
            if trace is not None and result == P:  # a role gives T or F; P is the ordinary content's
                trace.extend(self.carrying_equivalences(unit, rev, "CONSUMER:REALIZATION", value, budget))
            return result

        read = value
        if trace is not None:
            def read(node: Node) -> int:
                got = value(node)
                if got == P:
                    trace.append(node)
                return got

        return self.a.execution_current(basis, content_sat, read)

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
        A21's ``j₀`` as ``None`` when ``reliance`` is set. ``_valid`` takes their maximum."""

        return [(rid, min([currency, *(v for v, _ in factors)]))
                for rid, currency, factors in self._members(subject, acceptances, reliance, value)]

    def _members(self, subject: str, acceptances: list[str], reliance: Reliance | None,
                 value: Callable[[Node], int]) -> list[tuple[str | None, int, list[tuple[int, tuple[str, str]]]]]:
        """Each member of ``valid(s)``'s disjunction (``j₀`` as ``None``) with its currency and its term's other
        factors, each as ``(value, channel)``: ``("judgments", kind)``, ``("gate", gate)`` or ``("evidence",
        obligation)``. The term is the minimum of the currency and the factors (``_terms``); ``carrying_support``
        reads the same factors to find what carries a ``P``."""

        s = self.s
        domain = s.view.structure.domain(subject)
        # A19 effect 1 (catalogue §5.5): in valid(s) only, a LEGACY subject's required human gates are empty; its
        # exact-triple, current-tenure LEGACY_ACCEPTANCE (ACC) and every other factor are unchanged.
        gates = () if s.mode(subject) == "LEGACY" and a19(s) else s.policy.get(domain, "gates")
        members: list[tuple[str | None, int, Any]] = [(rid, value(("current", rid)), gates) for rid in acceptances]
        if reliance is not None:  # j0: kinds and evidence bind; gates by A19's mode rule, empty under term (3) (R-5)
            members.append((None, P, () if reliance.term == 3 else gates))
        out = []
        for rid, currency, member_gates in members:
            factors: list[tuple[int, tuple[str, str]]] = []
            for kind in s.policy.get(domain, "required_judgments"):
                factors.append((max([value(("current", q)) for q in self.required_judgments(subject)
                                     if s.record(q)["kind"] == kind] or [F]), ("judgments", kind)))
            for gate in member_gates:
                factors.append((self.gterm(subject, gate, value), ("gate", gate)))
            for obligation in s.evidence.required(subject):
                factors.append((self.a.ev(subject, obligation, value, self.base, self.j.nonind),
                                ("evidence", obligation)))
            out.append((rid, currency, factors))
        return out

    # -- A21's attribution (A-8; SD-313's inspectability default) ------------------------------------
    #
    # A node "carries" a P when its value is P and every expression between it and the value explained evaluates to P
    # (S2 combines values by minimum and maximum only, so a read at P ties with the result). The helpers below
    # read the same factors and entries the equations do, at this state's values; they never list a potential
    # dependency whose value does not reach the result. A P that is no record's or subject's value (base or a
    # triple's status from a PROVISIONAL S1 status, a QUALIFIED gate cap, an unavailable reference's cap, the cap of
    # an undisposed failing assessment, j0 itself) carries through no node.

    def _solved(self, node: Node) -> int:
        return self.values.get(node, F)

    def carrying_support(self, subject: str) -> list[Node]:
        """The nodes whose ``P`` carries ``valid(subject) == P``, deduplicated, in reading order. Empty unless
        ``valid(subject) == P``.

        When the disjunction's best term is ``P`` (none reaches ``T``), for each member whose term is ``P``: the member
        itself when its currency is ``P`` (``("current", rid)``; ``j₀`` is no node), then each factor at ``P``
        through ``factor_carriers``. A member that does not act, is superseded or is otherwise not current has
        currency ``F``, so its term is ``F`` and it carries nothing. Then, when ``qual(subject)`` is ``P``, the
        disposition judgments carrying it (``Assessments.qual_carriers``). The triple's status is an S1 fact."""

        if self.valid(subject) != P:
            return []
        owner = self.s.view.structure.subj(subject)
        acceptances = self.acceptances(owner)
        reliance = None if any(self.s.acts(rid) for rid in acceptances) else self.reliance(owner)
        value = self._solved
        out: list[Node] = []
        members = self._members(owner, acceptances, reliance, value)
        terms = [min([currency, *(v for v, _ in factors)]) for _, currency, factors in members]
        if max(terms, default=F) == P:
            for (rid, currency, factors), term in zip(members, terms):
                if term != P:
                    continue
                if rid is not None and currency == P:
                    out.append(("current", rid))
                for v, channel in factors:
                    if v == P:
                        out += self.factor_carriers(owner, channel, value)
        if self.a.qual(owner, value, self.base, self.j.nonind) == P:
            out += [("current", d) for d in self.a.qual_carriers(owner, value, self.base, self.j.nonind)]
        return list(dict.fromkeys(out))

    def factor_carriers(self, subject: str, channel: tuple[str, str], value: Callable[[Node], int]) -> list[Node]:
        """For a factor of ``subject``'s term at ``P`` (``_members``' channel): the records whose currency carries it.
        A required kind: its required judgments at ``P`` (the factor is their maximum). A gate: its eligible decisions
        at ``P`` (the term is their minimum; a ``QUALIFIED`` cap is no record's value). An evidence obligation:
        ``Assessments.ev_carriers``."""

        kind, key = channel
        if kind == "judgments":
            return [("current", q) for q in self.required_judgments(subject)
                    if self.s.record(q)["kind"] == key and value(("current", q)) == P]
        if kind == "gate":
            return [("current", rid) for rid in self.eligible_gate_decisions(subject, key)
                    if value(("current", rid)) == P]
        return [("current", a) for a in self.a.ev_carriers(subject, key, value, self.base, self.j.nonind)]

    def carrying_members(self, subject: str) -> list[str]:
        """The members of ``ACC(subject)`` among ``carrying_support``: those whose own currency carries
        ``valid(subject) == P``, in ``acceptances``' order."""

        owner = self.s.view.structure.subj(subject)
        carried = set(self.carrying_support(subject))
        return [rid for rid in self.acceptances(owner) if ("current", rid) in carried] if owner else []

    def carrying_premises(self, rid: str, budget: SearchBudget | None = None) -> list[Node]:
        """The nodes whose ``P`` carries ``current(rid) == P`` through its basis (§5.5's ``sat``), in basis order.
        Empty unless ``current(rid) == P``. Only entries whose ``sat`` is ``P`` are read (the currency is the minimum
        of ``base``, the offer currency and every ``sat``), each through ``entry_carriers``. ``base`` is an S0/S1
        constant and the offer currency is ``T`` or ``F``, so neither carries a ``P`` through a node."""

        if self.current(rid) != P:
            return []
        value = self._solved
        out: list[Node] = []
        for entry in self.entries(rid):
            if self.sat(entry, value, rid) == P:
                out += self.entry_carriers(entry, value, self.frame_of(rid), budget)
        return list(dict.fromkeys(out))

    def entry_carriers(self, entry: dict[str, Any], value: Callable[[Node], int], frame: Frame | None,
                       budget: SearchBudget | None = None) -> list[Node]:
        """For a basis entry whose ``sat`` is ``P``, the nodes carrying it: a ``record`` entry's record; a ``content``
        or ``validity`` entry's equivalence judgments on a widest path at ``P`` (``carrying_equivalences``; a frame
        role gives ``T`` or ``F``, so a ``P`` is the ordinary content's) and a ``validity`` entry's subject when it is
        ``P``; an ``execution`` entry's moved units' equivalences and bounding judgments at ``P``. ``identity`` gives
        ``T`` and ``standing`` reads a ``base`` (an S1 status): neither carries through a node. An equivalence search
        that stopped at its step budget adds its ``(BUDGET_STOP, unit)`` node (``carrying_equivalences``). Every
        search spends the query's ``budget`` (a fresh one when none is given)."""

        mode, target, cls = entry["mode"], entry["target"], entry["class"]
        if mode == "record":
            return [("current", target["record"])] if target["record"] in self.s.records else []
        if mode in ("content", "validity"):
            out = self.carrying_equivalences(target["unit"], target["rev"], cls, value, budget)
            subject = self.s.view.structure.subj(target["unit"]) if mode == "validity" else None
            if subject is not None and value(("valid", subject)) == P:
                out.append(("valid", subject))
            return out
        if mode == "execution":
            trace: list[Node] = []
            self.execution(target, value, frame, trace, budget)
            return trace
        return []

    def carrying_equivalences(self, unit: str, rev: str, cls: str, value: Callable[[Node], int],
                              budget: SearchBudget | None = None) -> list[Node]:
        """For ``content(unit, rev, cls) == P`` (§4.4's widest equivalence path): the covering equivalence judgments
        at ``P`` that lie on a path from ``rev`` to the current revision that visits no revision twice and whose
        every hop is at least ``P``, in ledger order (``simple_path_hops``). Each such path has width ``P``
        (``content`` is ``P``, so none reaches ``T``), and its ``P`` hops carry it.

        Admission bounds no hop's direction (it checks only that ``from`` and ``to`` existed, ``admission.checks``
        target references), so the hop graph can have cycles. Without an interior cycle the set is found in linear
        time, whatever the budget. With one, deciding whether a hop lies on such a path is NP-hard in general, so the
        exact search spends the steps left in the query's ``budget`` (``SearchBudget``: one per query, shared by all
        its searches; a fresh one when none is given). When it stops there, or finds the budget already spent, only
        hops already seen on a found path are named and a ``(BUDGET_STOP, unit)`` node is appended, which
        ``queries.blocked`` shows as a marker line. A repeated ``(unit, rev, cls)`` in the same query returns the
        memoized result and spends nothing. This is SC-A8-CYC's option (c), decided by SD-315 (item 163; detailing
        §11 item 16)."""

        budget = SearchBudget() if budget is None else budget
        key = (unit, rev, cls)
        if key in budget.memo:
            return list(budget.memo[key])
        out: list[Node] = []
        if self.content(unit, rev, cls, value) == P:
            hops, at_p = [], set()
            for q in self.equivalences(unit):
                target = self.s.record(q)["target"]
                got = value(("current", q)) if covers(target["class"], cls) else F
                if got >= P:
                    hops.append((q, target["from"], target["to"]))
                if got == P:
                    at_p.add(q)
            on_path, complete, steps = simple_path_hops(hops, rev, self.s.cur(unit), at_p, max(budget.left, 0))
            budget.charge(steps)
            out = [("current", q) for q, _, _ in hops if q in on_path]
            if not complete:
                out.append((BUDGET_STOP, unit))
        budget.memo[key] = out
        return list(out)


class _Exhausted(Exception):
    """The search spent its share of the step budget."""


def simple_path_hops(hops: list[tuple[str, str, str]], rev: str, current: str, wanted: set[str],
                     budget: int = EQUIVALENCE_STEP_BUDGET) -> tuple[set[str], bool, int]:
    """Of the hops ``(id, from, to)``, those in ``wanted`` that lie on a path from ``rev`` to ``current`` visiting no
    revision twice, as ``(certified, complete, steps)``. No recursion.

    A hop into ``rev``, out of ``current`` or from a revision to itself lies on no such path and is dropped. The rest
    is cut to the hops between a revision reachable from ``rev`` and one that reaches ``current`` (one forward and
    one backward search). Every path is a walk over these hops; when they form no cycle, every such walk visits no
    revision twice, so they are the answer, in linear time and with ``steps == 0``.

    Otherwise each pair of revisions ``(a, b)`` joined by a wanted hop is decided in turn, in hop order, by an exact
    search: a depth-first search over paths ``rev .. a`` that avoid ``b`` and ``current``, pruned where ``a`` is no
    longer reachable or ``current`` is no longer reachable from ``b`` around the path so far, and at ``a`` a search
    for a route ``b .. current`` around it. A found path certifies every pair on it. Each pair may spend the budget
    left divided by the pairs left; a second pass gives the pairs whose share ran out, in the same order, the budget
    the first pass left unspent, divided the same way (revision 3j: with one budget per query, a share that is never
    reclaimed would leave most of it unused). A pair still undecided after both passes, one whose own search ran out
    in both and that no found path certified (revision 3m), makes ``complete`` false: then
    ``certified`` holds only hops seen on a found path, never one that was not. Within the budget the result is
    exactly the hops on such a path. ``steps`` never exceeds ``budget``; with no budget left, a graph that needs the
    search is stopped at once."""

    usable = [(q, a, b) for q, a, b in hops if b != rev and a != current and a != b]
    out_of: dict[str, dict[str, None]] = {}
    into: dict[str, dict[str, None]] = {}
    for _, a, b in usable:
        out_of.setdefault(a, {})[b] = None
        into.setdefault(b, {})[a] = None
    ahead = _reached(rev, out_of)
    behind = _reached(current, into)
    relevant = [(q, a, b) for q, a, b in usable if a in ahead and b in behind]
    succ: dict[str, dict[str, None]] = {}
    pairs: dict[tuple[str, str], list[str]] = {}
    for q, a, b in relevant:
        succ.setdefault(a, {})[b] = None
        pairs.setdefault((a, b), []).append(q)
    if not _has_cycle(succ):
        return {q for q, _, _ in relevant if q in wanted}, True, 0
    if budget <= 0 and any(q in wanted for q, _, _ in relevant):
        return set(), False, 0  # the query's budget is spent: stopped without searching

    certified: set[tuple[str, str]] = set()
    asked = [pair for pair, qs in pairs.items() if any(q in wanted for q in qs)]
    left = budget
    for _ in range(2):  # the second pass gives the pairs still undecided what the first left unspent
        undecided = []
        for i, (a, b) in enumerate(asked):
            if (a, b) in certified:
                continue
            search = _PairSearch(succ, rev, current, left // (len(asked) - i))
            try:
                path = search.run(a, b)
            except _Exhausted:
                path = None
                undecided.append((a, b))
            left -= search.steps
            if path is not None:
                certified.update(zip(path, path[1:]))
        asked = undecided
    # complete when no asked pair is left undecided: a pair whose share ran out in the second pass is decided
    # after all if a later pair's path certified it (revision 3m)
    still_open = [pair for pair in asked if pair not in certified]
    return {q for pair in certified for q in pairs[pair] if q in wanted}, not still_open, budget - left


def _reached(start: str, edges: dict[str, dict[str, None]]) -> set[str]:
    seen, frontier = {start}, [start]
    while frontier:
        for nxt in edges.get(frontier.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                frontier.append(nxt)
    return seen


def _has_cycle(succ: dict[str, dict[str, None]]) -> bool:
    """Kahn's algorithm: a cycle exists iff some revision is never freed of incoming hops."""

    indegree: dict[str, int] = {}
    for a, nexts in succ.items():
        indegree.setdefault(a, 0)
        for b in nexts:
            indegree[b] = indegree.get(b, 0) + 1
    free = [v for v, n in indegree.items() if n == 0]
    done = 0
    while free:
        v = free.pop()
        done += 1
        for b in succ.get(v, ()):
            indegree[b] -= 1
            if indegree[b] == 0:
                free.append(b)
    return done != len(indegree)


class _PairSearch:
    """``simple_path_hops``' exact search for one pair, counting steps against ``limit``."""

    def __init__(self, succ: dict[str, dict[str, None]], rev: str, current: str, limit: int) -> None:
        self.succ, self.rev, self.current, self.limit, self.steps = succ, rev, current, limit, 0

    def tick(self) -> None:
        if self.steps >= self.limit:
            raise _Exhausted
        self.steps += 1

    def route(self, start: str, goal: str, avoid: set[str]) -> list[str] | None:
        """A path ``start .. goal`` through no revision in ``avoid`` (breadth first), or ``None``."""

        parent: dict[str, str | None] = {start: None}
        frontier = [start]
        while frontier and goal not in parent:
            nxt_frontier = []
            for v in frontier:
                for w in self.succ.get(v, ()):
                    self.tick()
                    if w not in parent and w not in avoid:
                        parent[w] = v
                        nxt_frontier.append(w)
            frontier = nxt_frontier
        if goal not in parent:
            return None
        path, v = [], goal
        while v is not None:
            path.append(v)
            v = parent[v]
        return path[::-1]

    def viable(self, at: str, a: str, b: str, on: set[str]) -> bool:
        """``a`` is reachable from ``at`` around the path and ``b``, and ``current`` from ``b`` around the path."""

        return (at == a or self.route(at, a, (on - {at}) | {b, self.current}) is not None) and \
            self.route(b, self.current, on) is not None

    def run(self, a: str, b: str) -> list[str] | None:
        """A path ``rev .. a, b .. current`` visiting no revision twice, or ``None`` when there is none."""

        rev = self.rev
        if not self.viable(rev, a, b, {rev}):
            return None
        stack, on = [(rev, iter(self.succ.get(rev, ())))], {rev}
        if rev == a:
            stack = []
        while stack:
            _, nexts = stack[-1]
            nxt = next(nexts, None)
            if nxt is None:
                on.discard(stack.pop()[0])
                continue
            self.tick()
            if nxt in on or nxt in (b, self.current):
                continue
            on.add(nxt)
            if nxt != a and self.viable(nxt, a, b, on):
                stack.append((nxt, iter(self.succ.get(nxt, ()))))
                continue
            if nxt == a:
                rest = self.route(b, self.current, on)
                if rest is not None:
                    return [v for v, _ in stack] + [a] + rest
            on.discard(nxt)
        if rev == a:
            rest = self.route(b, self.current, {rev})
            return [rev] + rest if rest is not None else None
        return None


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
