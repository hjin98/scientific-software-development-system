"""Gate-lift plan §4.6, L4m model 4: I5's three branches, the entry's readback, ``REF_REBASE_IDENTITY`` and acting in a
rebase frame (integration design I5, I8; Review V1; re-checks NB2, RB1; L4 checks B5, RB2, RRB1, RRB3).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.

Trees are maps of unit to content, and commits are toy objects whose identity is a digest of their tree, parents and
message, as Git's are of their bytes (I5's constant metadata). ``merge3`` is a unit-level three-way merge. Production
identities, the built ``merge3`` and the pure Git encoder are L4a's and L4b's tests, not this model's.

Readings:
* ``settled``: the accepted design I5/I8 with §4.6's L4b.
* ``empty_as_rebase`` (refuted, Review V1): an empty integration at a moved head integrates ``X' = (H, H, A)``.
* ``guard_pending_only`` (refuted, re-check NB2): ``REF_REBASE_IDENTITY`` compares pending transformations only.
* ``ancestry_filter`` (refuted, re-check RB1): unreadable parents read as "cannot match", so nothing is computed.
* ``exact_frame`` (refuted, re-check RRB1): a reader tests ``frame == {transformation: X}``.
* ``passing_and_never_lost_alike`` (refuted, re-check RRB3): every frame-``X'`` record is refused once ``X``
  integrates.
"""

from __future__ import annotations

import hashlib
import json


def _h(*parts) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:12]


COMMITS: dict[str, dict] = {}       # identity -> {"tree": ..., "parents": [...], "message": ...}


def commit(tree: dict, parents: tuple = (), message: str = "") -> str:
    cid = _h(sorted(tree.items()), list(parents), message)
    COMMITS[cid] = {"tree": dict(tree), "parents": list(parents), "message": message}
    return cid


def tree(c: str) -> dict:
    return COMMITS[c]["tree"]


def merge3(base: dict, head: dict, cand: dict) -> dict | None:
    out = {}
    for u in set(base) | set(head) | set(cand):
        b, h, c = base.get(u), head.get(u), cand.get(u)
        if h == c or c == b:
            v = h
        elif h == b:
            v = c
        else:
            return None                                          # a conflict
        if v is not None:
            out[u] = v
    return out


def tid(b: str, c: str, a=()) -> str:                            # id(X), catalogue §7.1
    return "X" + _h("ssds.transformation.v1", b, c, sorted(a))


LEDGER = "ledger-1"


def icommit(x: tuple, h: str, reading: str = "settled") -> tuple[str, str]:
    """(branch, C_n) of I5's function for ``x = (B, C, A)`` at head ``h``."""

    b, c, a = x
    merged = merge3(tree(b), tree(h), tree(c))
    if merged is None:
        raise ValueError("a conflict has no frame (I1 end 3a)")
    if merged == tree(h):
        return ("empty", h)
    if h == b:
        return ("unmoved", c)
    return ("merge", commit(merged, (h, c), f"ssds integrate {LEDGER} {tid(*x)} onto {h}"))


def entry(x: tuple, h: str, reading: str = "settled") -> dict:
    """The integration entry's three fields (I8) when ``x`` integrates at head ``h``."""

    branch, cn = icommit(x, h, reading)
    b, c, a = x
    if branch == "merge" or (branch == "empty" and reading == "empty_as_rebase" and h != b):
        return {"base_commit": h, "admitted_commit": cn, "integrates": tid(h, cn, a)}
    return {"base_commit": h, "admitted_commit": cn, "integrates": tid(b, c, a)}


def readback(e: dict, submitted: list[tuple]) -> list[tuple]:
    """The submitted transformations an entry matches (I5's two readings over S0 submissions)."""

    out = []
    for x in submitted:
        b, c, a = x
        if tid(b, c, a) == e["integrates"]:
            out.append(x)                                        # reading 1: the empty and unmoved branches
            continue
        try:
            branch, cn = icommit(x, e["base_commit"])
        except ValueError:
            continue
        if branch == "merge" and cn == e["admitted_commit"] and tid(e["base_commit"], cn, a) == e["integrates"]:
            out.append(x)                                        # reading 2: the merge branch's inverse
    return out


def parents(c: str, readable: bool = True):
    return tuple(COMMITS[c]["parents"]) if readable else None


def rebase_identity_refused(x2: tuple, submitted: list[tuple], status: dict, readable: bool = True,
                            reading: str = "settled") -> bool:
    """Step 2's ``REF_REBASE_IDENTITY`` for a new ``TASK_RESULT`` submitting ``x2``, in both orders."""

    def candidates(pool):
        return [x for x in pool if reading != "guard_pending_only" or status.get(tid(*x)) == "pending"]

    def is_rebase_of(y: tuple, x: tuple, can_read: bool) -> bool:   # y = X'_{base(y)} of x?
        b2, c2, a2 = y
        ps = parents(c2, can_read)
        if ps is None and reading == "ancestry_filter":
            return False                                         # treated as "cannot match": nothing computed
        if ps is not None and ps != (b2, x[1]):
            return False                                         # parents decide only that no spec can match
        try:
            branch, cn = icommit(x, b2)
        except ValueError:
            return False
        return branch == "merge" and tid(b2, cn, x[2]) == tid(*y)    # the spec's equality decides

    pool = candidates([x for x in submitted if x != x2])
    return any(is_rebase_of(x2, x, readable) for x in pool) or any(is_rebase_of(x, x2, readable) for x in pool)


# ---------------------------------------------------------------- step 2's rebase frame (L4b)


def rebase_frame_admitted(frame: dict, submitted: list[tuple], heads: set, integrated: set = frozenset(),
                          never_lost: bool = False) -> bool:
    """Step 2 admits a frame record ``{transformation: X', base: B', candidate: C', adopts: A', rebases: X}`` iff
    ``X'``'s field is ``id(B', C', A')`` and differs from ``id(X)``, ``B'`` is an admitted head, ``X`` is submitted
    (and not integrated, unless the record is never-lost), ``icommit(X, B')`` is the merge branch with ``C'`` its
    commit, ``A' = A``, and ``A = ∅`` until A12 (gate-lift plan §4.6, L4b; checks B5, RB2, RRB3)."""

    b2, c2, a2 = frame["base"], frame["candidate"], tuple(frame["adopts"])
    x = next((y for y in submitted if tid(*y) == frame["rebases"]), None)
    if x is None or b2 not in heads:
        return False
    if frame["transformation"] != tid(b2, c2, a2) or frame["transformation"] == tid(*x):
        return False
    if tid(*x) in integrated and not never_lost:
        return False
    if a2 != x[2] or x[2]:
        return False                                             # A' = A, and A = ∅ until A12
    try:
        branch, cn = icommit(x, b2)
    except ValueError:
        return False
    return branch == "merge" and cn == c2


# ---------------------------------------------------------------- acting in a rebase frame


def in_enactment_frame(frame: dict, x_id: str, reading: str = "settled") -> bool:
    if reading == "exact_frame":
        return frame == {"transformation": x_id}
    return frame.get("transformation") == x_id or frame.get("rebases") == x_id


def frame_record_admitted(never_lost: bool, x_integrated: bool, reading: str = "settled") -> bool:
    """Step 2's integration condition for a frame-``X'`` record (L4b, RB2, RRB3)."""

    if reading == "passing_and_never_lost_alike":
        return not x_integrated
    return never_lost or not x_integrated
