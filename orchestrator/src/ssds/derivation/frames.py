"""Transformation frames: identity, the frame state, basis-entry roles and existence (catalogue §7.1-§7.4).

At admitted head ``n`` the frame ``D_n[X]`` of ``X = (B, C, A)`` is derivation
over the same ledger prefix with the observed tree replaced by the pinned merge
``M_n(X)`` of ``tree(C)`` onto ``T_n`` with base ``tree(B)``, and effective
structure replaced by ``Σ_n ⊕ Δ_Σ(X)``. Without a clean merge or a well-formed
``Δ_Σ(X)`` the frame does not exist (§7.4); machinery never resolves a conflict.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from ssds.content import Structure, Tree, TreeView, merge3, value_from_json, value_to_json, write_set
from ssds.ledger.read import CUTOVER_RULESET, MODE_INHERITANCE_SYSTEMS, submits

from .history import History, manifest_decl
from .modes import InitialMode, initial_modes, write_modes
from .state import F, T, State


@dataclass(frozen=True)
class Transformation:
    id: str
    base: str
    candidate: str
    adopts: tuple[tuple[tuple[str, str], Any], ...] = field(default=())
    #: for a rebase ``X'``, the transformation it rebases (SD-69; L4b); ``None`` for a submitted ``X``
    rebases: str | None = None


def transformation_of(state: State, transformation_id: str) -> Transformation | None:
    """``X`` as the task result that first submitted it fixed it (§7.1), or a rebase ``X' = (B', C', A)`` as the
    admitted frame record that first declared it (catalogue §8.3 step 2; gate-lift plan §4.6, L4b). ``X'``'s roles are
    computed from ``(B', C')`` (F33) and its enactment is ``X``'s."""

    for rid in state.of_kind("TASK_RESULT"):
        target = state.record(rid)["target"]
        if target.get("transformation") == transformation_id and submits(target):
            adopts = tuple((tuple(a["key"]), a["value"]) for a in target.get("adopts", []))
            return Transformation(transformation_id, target["base"], target["candidate"], adopts)  # type: ignore[arg-type]
    found = state.h.rebase(transformation_id, state.n)  # read back no later than this state (review of 741da124, K2)
    if found is not None and found[0] in state.submissions:
        rebases, base, candidate, adopts, _ = found  # only a rebase of a submitted X (L4b check B2)
        return Transformation(transformation_id, base, candidate, adopts, rebases)
    return None


def in_enactment_frame(state: State, frame: Any, transformation_id: str) -> bool:
    """Whether a record's declared ``frame`` is ``X``'s, or a rebase of ``X`` (gate-lift plan §4.6, L4b; re-check
    RRB1): the one frame test the item's reviews, ``REVIEW(X)``'s answers, conformance's current observations and the
    brief read, so a frame-``X'`` record counts in ``X``'s enactment (§5.2, §7.6, F33)."""

    if not isinstance(frame, dict) or not isinstance(frame.get("transformation"), str):
        return False
    named = frame["transformation"]
    return named == transformation_id or state.h.rebased(named, state.n) == transformation_id


class Frame:
    """``D_n[X]``: the view a frame state evaluates in, plus the facts its roles read."""

    def __init__(self, history: History, position: int, x: Transformation, enactment: str | None,
                 candidate_tree: Tree | None = None) -> None:
        self.h = history
        self.n = position
        self.x = x
        self.enactment = enactment
        manifest = history.manifest_path
        self.base_tree: Tree = history.trees(x.base)
        self.candidate_tree: Tree = candidate_tree if candidate_tree is not None else history.trees(x.candidate)
        self.head_tree: Tree = history.tree(position)
        self.merged, self.conflict = merge3(self.base_tree, self.head_tree, self.candidate_tree, manifest)
        sigma = dict(history.sigma(position))
        for key, value in self.structure_delta.items():
            if value is None:
                sigma.pop(key, None)
            else:
                sigma[key] = value
        self.structure = Structure(sigma)
        self.view = TreeView(self.merged if self.merged is not None else self.head_tree, self.structure, manifest)

    def entry_deltas(self) -> list[dict[str, Any]]:
        """``Σ_n → Σ_{n+1}`` as an admission entry records it (§8.3 step 9; reading F27): every key whose value the
        frame's structure changes, ``ADOPTED`` for a key ``A`` names and ``AUTHORED`` otherwise."""

        before, after = dict(self.h.sigma(self.n)), self.structure.decl
        adopted = {key for key, _ in self.x.adopts}
        return [{"key": list(key), "value": None if after.get(key) is None else value_to_json(key[1], after[key]),
                 "source": "ADOPTED" if key in adopted else "AUTHORED"}
                for key in sorted(set(before) | set(after)) if before.get(key) != after.get(key)]

    @cached_property
    def structure_delta(self) -> dict[tuple[str, str], Any]:
        """``Δ_Σ(X)``: the declaration changes ``C`` authors relative to ``B``, with the adopted deltas ``A``."""

        manifest = self.h.manifest_path
        before = manifest_decl(TreeView(self.base_tree, Structure({}), manifest)) or {}
        after = manifest_decl(TreeView(self.candidate_tree, Structure({}), manifest)) or {}
        delta = {k: after.get(k) for k in set(before) | set(after) if before.get(k) != after.get(k)}
        for key, value in self.x.adopts:
            delta[key] = value_from_json(key[1], value)
        return delta

    @cached_property
    def structural(self) -> Any:
        """Step 4 (a)-(c) of ``X`` at this frame's position: the one structural owner (plan §3.1, 4c-ii)."""

        from .structural import StructuralCheck

        return StructuralCheck(State(self.h, self.n), self)

    @cached_property
    def exists(self) -> bool:
        """A clean merge and a well-formed proposed structure: no finding of the structural owner (Manual §7.4:
        "every structural check except the enactment condition"; reading F18). The enactment condition is
        Admission's."""

        if self.merged is None:
            return False
        return not self.structural.findings

    @property
    def head_view(self) -> TreeView:
        """``T_n`` under ``Σ_n``: the write set's head side (§1.2)."""

        return self.h.view(self.n)

    # -- one structure, the frame's (the integration design I2; gate-lift plan §4.6, L4c) ---------------------------

    @staticmethod
    def rev_f(view: TreeView, unit: str) -> str | None:
        """``rev_F(u, t)``: ``u``'s revision in ``view``, ``ABSENT`` (``None``) where its terms resolve to nothing."""

        if unit not in view.structure.units or view.regions.get(unit) is None:
            return None
        return view.rev(unit)

    @cached_property
    def head_view_f(self) -> TreeView:
        """``T_n`` under the frame's structure ``F = Σ_n ⊕ Δ_Σ(X)``: what a frame-X record's roles read the head as."""

        return TreeView(self.head_tree, self.structure, self.h.manifest_path)

    @cached_property
    def own_units(self) -> frozenset[str]:
        """``Δ_F(X)``: the units of ``F`` whose ``rev_F`` differs between ``tree(B)`` and ``tree(C)`` (I2)."""

        return frozenset(u for u in self.structure.units
                         if self.rev_f(self._base_view, u) != self.rev_f(self._candidate_view, u))

    @cached_property
    def own_unit_moved(self) -> frozenset[str]:
        """I2's predicate at this head: the units of ``Δ_F(X)`` whose ``rev_F`` in ``T_n`` differs from ``tree(B)``.
        Non-empty is I1's end 3 (an own-unit move). A move made before ``x``'s admission is caught at it, since the
        head is compared with ``tree(B)``, not with the previous head; an identical change by the head is a move."""

        return frozenset(u for u in self.own_units
                         if self.rev_f(self.head_view_f, u) != self.rev_f(self._base_view, u))

    @cached_property
    def no_frame(self) -> str | None:
        """Why ``D_n[X]`` does not exist, or ``None`` (R45): ``"conflict"`` where the merge conflicts (no structural
        findings exist then, ``structural.py``), ``"freeze"`` where every finding is a challenge freeze (the freeze
        wait, SD-165), ``"ill-formed"`` for any other finding (I1 end 3a)."""

        if self.merged is None:
            return "conflict"
        findings = self.structural.findings
        if not findings:
            return None
        return "freeze" if all(f.code.startswith("FREEZE_") for f in findings) else "ill-formed"

    @cached_property
    def inherits_modes(self) -> bool:
        return self.h.ruleset(self.n)["system"] in MODE_INHERITANCE_SYSTEMS

    @cached_property
    def mode_assignments(self) -> dict[str, InitialMode]:
        if not self.inherits_modes or self.merged is None or not self.structure_delta:
            return {}
        before = TreeView(self.merged, self.head_view.structure, self.h.manifest_path)
        return initial_modes(before, self.view, self.h.modes(self.n), self.h.former_subjects(self.n))

    @cached_property
    def cutovers(self) -> dict[str, Any]:
        """This enactment's admitted subject facts, without an existence or acceptance premise (7a-R4)."""

        from .cutover import records

        if self.h.ruleset(self.n)["system"] != CUTOVER_RULESET:
            return {}
        state = State(self.h, self.n)
        if self.enactment is None or self.enactment in state.integrated:
            return {}
        return {fact.record["fields"]["subject"]: fact for fact in records(state, self.enactment)}

    def starts_tenure(self, subject: str) -> bool:
        """One classification for prospective acceptance, preflight and revision runs (7a-R5)."""

        return subject in self.structural.tenure_starts

    def mode_spec(self, subject: str) -> Mapping[str, Any]:
        # M3: a part inherits its subject's prospective mode; it has no independent mode.
        owner = self.structure.subj(subject) if subject in self.structure.units else subject
        if owner in self.cutovers:
            return self.cutovers[owner].record["fields"]["to"]
        if subject in self.mode_assignments:
            return self.mode_assignments[subject].value or {}
        return self.h.mode(self.n, subject)

    @cached_property
    def write_set(self) -> dict[str, frozenset[str]]:
        """The one write set of ``X`` (§1.2): ``T_n`` under ``Σ_n`` against ``M_n(X)`` under ``Σ_n ⊕ Δ_Σ(X)``,
        with each side's governance modes; empty when the merge conflicts."""

        if self.merged is None:
            return {}
        head = self.head_view
        modes = self.h.modes(self.n)
        initial = {**self.mode_assignments, **{
            subject: InitialMode(fact.record["fields"]["to"]) for subject, fact in self.cutovers.items()
        }}
        return write_set(head, self.view, write_modes(head.structure, modes, complete=self.inherits_modes),
                         write_modes(self.structure, modes, complete=self.inherits_modes, initial=initial))

    @cached_property
    def reverted(self) -> tuple[str, ...]:
        """S-10 item 2's revert predicate on the candidate (Manual §16.11 (b), §15.7; gate-lift L2b): each unit ``u``
        of the effect-keyed write set (§1.2) with ``rev_X(u) ≠ rev_head(u)`` where ``rev_X(u)`` is a revision ``u``
        held at some admitted position from genesis to this frame's head, read through historical views (the
        history's ``produced`` fold). ``rev_X(u)`` is ``u``'s revision in ``M_n(X)`` under ``Σ_n ⊕ Δ_Σ(X)``, the
        write set's own merged side. Byte identity only: a partial revert is not detected (§32.2), and absence is no
        revision, so a deletion is never a revert; a unit whose revision is unchanged (a declaration change) is
        not one either."""

        if self.merged is None:
            return ()
        head, merged = self.head_view, self.view
        out = []
        for unit in sorted(self.write_set):
            if unit not in merged.structure.units or merged.regions.get(unit) is None:
                continue  # absent in the candidate's merge: no revision
            rev = merged.rev(unit)
            if unit in head.structure.units and head.regions.get(unit) is not None and head.rev(unit) == rev:
                continue
            if self.h.produced(unit, rev, self.n):
                out.append(unit)
        return tuple(out)

    @cached_property
    def restored(self) -> tuple[str, ...]:
        """The subjects the candidate restores (§19.4): a subject of the frame's structure, not a subject at the head,
        whose identity or ``renamed_from`` lineage names a former subject that is not a subject at the head, whether
        absent there or demoted to a part ("a later restoration starts a new tenure", catalogue §7.6; L2 check N3). A
        source that is a head subject (an ordinary rename) restores nothing; a promotion of a part that was never a
        subject is not one."""

        head = self.head_view.structure
        earlier = self.h.former_subjects(self.n)
        out = []
        for uid, unit in sorted(self.structure.units.items()):
            if not unit.subject or (uid in head.units and head.units[uid].subject):
                continue
            if any(src in earlier and not (src in head.units and head.units[src].subject)
                   for src in {uid, *unit.renamed_from}):
                out.append(uid)
        return tuple(out)

    @cached_property
    def changed_files(self) -> dict[str, tuple[bytes | None, bytes | None]]:
        """Path -> (``T_n`` bytes, ``M_n(X)`` bytes) for every file the merge changes; empty on a conflict."""

        if self.merged is None:
            return {}
        head, merged = self.head_tree, self.merged
        out = {}
        for path in sorted(set(head) | set(merged)):
            before = head[path].data if path in head else None
            after = merged[path].data if path in merged else None
            if before != after:
                out[path] = (before, after)
        return out

    @cached_property
    def _base_view(self) -> TreeView:
        return TreeView(self.base_tree, self.structure, self.h.manifest_path)

    @cached_property
    def _candidate_view(self) -> TreeView:
        return TreeView(self.candidate_tree, self.structure, self.h.manifest_path)

    @cached_property
    def changed(self) -> frozenset[str]:
        """``Δ(X)``: the effective units whose revision in ``tree(C)`` differs from ``tree(B)``."""

        return frozenset(u for u in self.structure.units if self._base_view.rev(u) != self._candidate_view.rev(u))

    @property
    def base_view(self) -> TreeView:
        """``tree(B)`` under the frame's structure."""

        return self._base_view

    @property
    def candidate_view(self) -> TreeView:
        """``tree(C)`` under the frame's structure."""

        return self._candidate_view

    def candidate_rev(self, unit: str) -> str | None:
        """The revision ``tree(C)`` gives ``unit`` under the frame's structure."""

        return self._candidate_view.rev(unit) if unit in self.structure.units else None

    def role(self, unit: str, rev: str) -> str:
        """The role of a ``content`` entry ``(u, r)`` of a frame-``X`` record (§7.3)."""

        if unit not in self.changed:
            return "context"
        if rev == self._base_view.rev(unit):
            return "before-image"
        if rev == self._candidate_view.rev(unit):
            return "output"
        return "never"


def integrating_position(state: State, transformation_id: str) -> int | None:
    """The admission at or before ``state``'s position that integrated ``X``, if any: one naming ``X`` itself, or a
    rebase ``X'`` of it, declared or read back from its entry (gate-lift plan §4.9, R97; ``h.rebased``)."""

    found = [k for k, i in state.h.integrations.items() if k <= state.n and i.transformation
             and (i.transformation == transformation_id or state.h.rebased(i.transformation, k) == transformation_id)]
    return min(found) if found else None


def frame_of(state: State, x: Transformation) -> Frame:
    """``X``'s frame where its checks read it (reading F17): at ``state``'s head while ``X`` is unintegrated;
    once integrated at ``k``, its tree and structure facts fixed at ``k - 1``, the head its integration merged
    onto. Currency is never read from the second: an integrated enactment's records are current in the
    admitted state (catalogue §7.3)."""

    k = integrating_position(state, x.id)
    return frame_at(state.h, state.n if k is None else k - 1, x, state.enactment(x.id))


def role_sat(frame: Frame, unit: str, rev: str, in_frame: bool, ordinary: int) -> int:
    """``sat`` of a frame record's content entry by its role, in the frame or after integration."""

    role = frame.role(unit, rev)
    if role == "never":
        return F
    if role == "before-image":
        if not in_frame:
            return T  # after the integrating admission: a fixed fact about what it transformed
        # "while the live head still has it" (§7.3), read under the frame's one structure F (I2; L4c): the
        # before-image of a unit X creates or whose scope X widens is read as the roles read tree(B)
        return T if Frame.rev_f(frame.head_view_f, unit) == rev else F
    return ordinary  # output and context: ordinary currency in the state at hand


def frame_destination(history: History, position: int, x: Transformation) -> tuple[str, str] | None:
    """``(id(Y), the commit a frame run executes on)`` for a pending ``X`` at head ``position`` (the integration design
    I5, I7; gate-lift plan §4.7, R57, R59): ``Y = X`` on ``icommit(X, B_n)``'s empty branch (``B_n``) and unmoved one
    (``C``), else ``X'_{B_n}`` on its merge commit. ``None`` where no spec exists (a conflict, a non-SHA-1 product) or
    ``A ≠ ∅`` on the merge branch (an adopting rebase is refused until A12)."""

    from ssds.ledger.read import transformation_id

    from .icommit import icommit_spec

    head = history.head(position)
    try:
        spec = icommit_spec(x, head, history.trees, history.manifest_path, history.ledger_id)
    except Exception:  # an unreadable tree: no destination, so no frame run
        return None
    if spec is None:
        return None
    if spec.branch != "merge":
        return x.id, spec.commit
    if x.adopts:
        return None
    return transformation_id(head, spec.commit), spec.commit


def integration_target(history: History, head: str, x: Transformation) -> Transformation | None:
    """``Y``, what an integration of a pending ``X`` at the reconciled head ``B_n = head`` integrates (the integration
    design I5, I6 (2); gate-lift plan §4.9, R96): ``X`` itself on ``icommit(X, B_n)``'s empty and unmoved branches,
    else ``X'_{B_n} = Transformation(id(X'), B_n, C_n, A, rebases=id(X))``, built here from the spec and never read
    from a declaring record ("always rebased from ``X``, never chained"). ``None`` where no spec exists (a conflict, a
    non-SHA-1 merge, a merged path map that is no Git tree), or on the merge branch with ``A ≠ ∅`` (an adopting rebase
    waits for A12, I11). A tree that cannot be read raises, as ``Frame`` does."""

    from ssds.ledger.read import transformation_id

    from .icommit import icommit_spec

    spec = icommit_spec(x, head, history.trees, history.manifest_path, history.ledger_id)
    if spec is None:
        return None
    if spec.branch != "merge":
        return x
    if x.adopts:
        return None
    return Transformation(transformation_id(head, spec.commit), head, spec.commit, (), x.id)


def integration_fields(frame: Frame, base: str) -> tuple[dict[str, Any], tuple[str, Tree] | None]:
    """I8's integration entry fields for ``frame``'s transformation at ``B_n = base`` (gate-lift plan §4.9, R107), the
    one owner the trial and Admission's entry both read, so the committed entry equals the trial entry (Phase F 6c):
    ``({admitted_commit: C_n, integrates: id(Y), adopted_deltas}, (C_n, tree(C_n)) or None)``, the second the tree a
    reader overlays until ``C_n`` is written (the merge branch only).

    For ``Y = X'`` (a frame whose transformation rebases ``X``), ``C_n`` is its candidate and its base must be
    ``B_n``. For ``X`` itself, ``C_n = icommit(X, B_n)``: ``id(X)`` on the empty and unmoved branches; on the merge
    branch ``id(X'_{B_n})``, never ``id(X)`` (R107). No spec, or an adopting merge, raises ``ValueError``."""

    from ssds.ledger.read import transformation_id

    from .icommit import icommit_spec

    x = frame.x
    deltas = frame.entry_deltas()
    if x.rebases is not None:
        if x.base != base:
            raise ValueError(f"the rebase {x.id} is onto {x.base}, not B_n {base} (I5)")
        return {"admitted_commit": x.candidate, "integrates": x.id, "adopted_deltas": deltas}, \
            (x.candidate, frame.candidate_tree)
    spec = icommit_spec(x, base, frame.h.trees, frame.h.manifest_path, frame.h.ledger_id)
    if spec is None:
        raise ValueError(f"no integration commit of {x.id} at {base}: no C_n (I5)")
    if spec.branch != "merge":
        return {"admitted_commit": spec.commit, "integrates": x.id, "adopted_deltas": deltas}, None
    if x.adopts:
        raise ValueError(f"an adopting rebase of {x.id} waits for A12 (I11)")
    return {"admitted_commit": spec.commit, "integrates": transformation_id(base, spec.commit),
            "adopted_deltas": deltas}, (spec.commit, spec.tree)


def integration_frame_at(history: History, position: int, y: Transformation, enactment: str | None) -> Frame:
    """``D_n[Y]``'s frame for a ``Y`` :func:`integration_target` built (gate-lift plan §4.9, R96). For ``Y =
    X'_{B_n}``, ``tree(C')`` is the spec's merged tree, read from derivation's own inputs (I5: derivation computes
    ``C'`` "from its own inputs"), so the frame is evaluable before any writer has written ``C'`` (Admission
    materializes it at validation, the Dispatcher before a rerun: R95). A declared or read-back ``X'`` keeps reading
    ``tree(C')`` (``frame_at``)."""

    tree = None
    if y.rebases is not None:
        from .icommit import icommit_spec

        submitted = history._submitted.get(y.rebases)
        spec = icommit_spec(submitted[0], y.base, history.trees, history.manifest_path, history.ledger_id) \
            if submitted is not None else None
        if spec is None or not spec.rebase or spec.commit != y.candidate:
            raise ValueError(f"{y.id} is not the integration commit's rebase of {y.rebases} onto {y.base} (I5)")
        tree = spec.tree
    return frame_at(history, position, y, enactment, tree)


def frame_at(history: History, position: int, x: Transformation, enactment: str | None,
             candidate_tree: Tree | None = None) -> Frame:
    """``Frame(history, position, x, enactment)``, one per History: a Frame and its frame state are pure functions of
    these, and nothing writes either after construction, so the readers of one derivation share them (gate-lift plan
    §4.7, L5g's cost: a within-derive memo, not a cross-derive cache, G18)."""

    frames = history.__dict__.setdefault("_frames", {})
    key = (position, x.id, x.base, x.candidate, x.rebases, enactment)
    for frame in frames.get(key, ()):
        if frame.x == x:
            return frame
    frame = Frame(history, position, x, enactment, candidate_tree)
    frames.setdefault(key, []).append(frame)
    return frame


def frame_state(history: History, position: int, transformation_id: str, base_state: State,
                transformation: Transformation | None = None) -> State | None:
    """The state ``D_n[X]``, or None when ``X`` is unknown or its frame does not exist. ``transformation``, when given,
    is ``X`` itself (Admission's ``Y`` from :func:`integration_target`, which no record declares yet: gate-lift plan
    §4.9, R96), its enactment that of the transformation it rebases, its frame :func:`integration_frame_at`'s."""

    x = transformation if transformation is not None else transformation_of(base_state, transformation_id)
    if x is None:
        return None
    if transformation is not None:
        enactment = base_state.enactment(x.rebases or transformation_id)
        frame = integration_frame_at(history, position, x, enactment)
    else:
        frame = frame_at(history, position, x, base_state.enactment(transformation_id))
    if not frame.exists:
        return None
    states = history.__dict__.setdefault("_frame_states", {})
    if id(frame) not in states:
        states[id(frame)] = State(history, position, frame)
    return states[id(frame)]


def frame_submission(support: Any, frame_id: str) -> Transformation | None:
    """Resolve R57's evidence address through pending items (R58), never through an ended submission."""

    from .workflow import Workflow

    w = Workflow(support)
    seen: set[str] = set()
    for item in [*w.items.all, *(p for i in w.items.all for p in i.parts)]:
        pending = item.pending
        if pending is None or pending.transformation in seen:
            continue
        seen.add(pending.transformation)
        x = transformation_of(support.s, pending.transformation)
        destination = frame_destination(support.s.h, support.s.n, x) if x is not None else None
        if destination is not None and destination[0] == frame_id:
            return x
    return None
