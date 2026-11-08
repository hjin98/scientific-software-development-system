"""Gate-lift plan §4.9 (L7, R111): the integration design's models owed for L7, as cases over a small text model of
the commit graph, the ledger's entries and one Admission incarnation's clock.

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module, and the
model never imports the production code: it is a reading of the texts, not of ``derivation`` or ``admission``.

The cases (R111): C24's ``deep_equivalent`` case (``OVERTAKEN`` under (a)); the takeover instant (R102); "``E``
becomes ``obs``" (R100) and its refusal for a fence effect (I9); I5's branches through the entry and the readback
(I8, R97), the merge branch with no declaring record included. Expectations are written from catalogue §22.1-§22.3,
the integration design I5, I8 and I9 (accepted as SD-164 to SD-170; C24's (a) as SD-170) and the gate-lift plan's
R97, R100, R102 and R104; never from running the rules (§1: the models are an inventory of cases, never an oracle by
their own output). ``refutes`` names the source each refuted reading is raised against. §22.3's failure-point table
is ``cases_gl_l6``'s and runs again against the real publisher in ``test_gate_lift_l7e`` (R111).

The model. A commit is ``(tree, parents)``, a tree a mapping of paths to contents; ``reaches(a, b)`` is "``b`` is
``a`` or an ancestor of ``a``". ``merge3`` is the per-path three-way merge (a conflict where both sides changed a
path differently). ``icommit`` is I5's function; identities are tuples, so equal inputs give equal commits.
"""

from __future__ import annotations

from cases_s5_1 import S5Case

PENDING, PUBLISHED, OVERTAKEN = "PENDING", "PUBLISHED", "OVERTAKEN"


class Graph:
    def __init__(self) -> None:
        self.commits: dict[str, tuple[dict, tuple[str, ...]]] = {}

    def add(self, name: str, tree: dict, *parents: str) -> str:
        self.commits[name] = (dict(tree), tuple(parents))
        return name

    def tree(self, c: str) -> dict:
        return self.commits[c][0]

    def reaches(self, a: str, b: str) -> bool:
        seen, stack = set(), [a]
        while stack:
            c = stack.pop()
            if c == b:
                return True
            if c not in seen:
                seen.add(c)
                stack.extend(self.commits[c][1])
        return False

    def equivalent(self, x: str, b: str, c: str) -> bool:
        """§22.1: "a commit reachable from obs (or equal to it) that descends from B_n and has C_n's tree"; here the
        commit ``x`` itself."""

        return self.tree(x) == self.tree(c) and self.reaches(x, b)


# ---------------------------------------------------------------------- C24: an equivalent publication below obs


def deep_equivalent(reading: str = "settled"):
    """The integration design I9, "Equivalence below obs" (Review V2's ``deep_equivalent`` graph): ``Q`` is an
    equivalent publication of ``n`` (``tree(C_n)``, on ``B_n``, not ``C_n``), and the first later ``obs`` is ``R``, a
    child of ``Q`` with another tree. Under C24's (a), F43's conservative class: "a deeper equivalent publication,
    below an obs that neither is nor reaches C_n, is not searched, so such an admission reads OVERTAKEN". The table's
    second row and step 9's acceptance "need an equivalent publication equal to L or obs", decided exactly: with
    ``L = Q`` the next entry observes ``Q`` and ``n`` is ``PUBLISHED``."""

    g = Graph()
    g.add("B", {"a": "0"})
    g.add("C", {"a": "1"}, "B")
    g.add("Q", {"a": "1"}, "B")
    g.add("R", {"a": "1", "b": "2"}, "Q")

    def pub(obs: str) -> str:
        if obs == "C" or g.reaches(obs, "C") or g.equivalent(obs, "B", "C"):
            return PUBLISHED
        if reading == "deep_search" and any(g.equivalent(x, "B", "C") for x in g.commits if g.reaches(obs, x)):
            return PUBLISHED
        return OVERTAKEN

    return pub("R"), pub("Q")


# ----------------------------------------------------------------------------------------- R102: the takeover instant


class Clock:
    """One incarnation's memory of the instant it first observed each effect awaiting takeover (R102)."""

    def __init__(self, reading: str, inherited: dict | None = None) -> None:
        self.reading = reading
        self.first: dict[int, float] = dict(inherited or {}) if reading == "inherited" else {}

    def due(self, n: int, now: float, wait: float) -> bool:
        if self.reading == "restarted_by_calls":
            self.first[n] = now
        first = self.first.setdefault(n, now)
        return now - first >= wait


def takeover_instant(reading: str = "settled"):
    """R102: §22.3 reads "300 seconds after n is admitted with no successor", but "Entries carry no time, so no
    incarnation can read when n was admitted". So "the wait runs from this incarnation's first observation of the
    condition ... on its injected monotonic clock. That instant is never earlier than n's admission, so no fence is
    appended earlier than the text allows"; "The instant is held per effect ... It is not restarted by later calls. A
    restarted process is a new incarnation and starts again". ``n`` is admitted at 0; incarnation ``Q`` first finds
    ``L = B_n`` at 50 and calls every 50 seconds; it is restarted (``Q#2``) at 200 in the second run. Returns each
    run's first fencing instant (None: never) and whether no fence comes earlier than 300 seconds after ``n``."""

    def first_fence(start: float, inherited: dict | None = None) -> tuple[float | None, dict]:
        clock = Clock(reading, inherited)
        t = start
        while t <= 1000.0:
            if clock.due(1, t, 300.0):
                return t, clock.first
            t += 50.0
        return None, clock.first

    once, before_restart = first_fence(50.0)
    restarted, _ = first_fence(200.0, inherited=before_restart)
    never_early = all(t is None or t >= 300.0 for t in (once, restarted))
    return once, restarted, never_early


# ------------------------------------------------------------------------- R100: "E becomes obs", and its refusal


def accepts(g: Graph, effect: tuple[str, str, str] | None, expected: str, obs: str, reading: str) -> bool:
    """R100's ``publication.accepts``: ``obs`` is ``E``, or an equivalent publication, equal to ``obs``, of the
    latest pending admission effect; "A fence effect and a records-only admission have none (I9)"."""

    if obs == expected:
        return True
    if effect is None:
        return False
    b, c, kind = effect
    if kind == "fence" and reading != "fence_equivalence":
        return False
    return g.equivalent(obs, b, c)


def fold(entries: list[dict], g: Graph, reading: str = "settled") -> list[str]:
    """The fold's head after each entry (§22.2: "any entry ... E becomes obs (same tree)"; R100: "in History._fold, an
    entry other than an absorption whose obs is non-null and differs from the folded head sets the head to obs
    before the entry is applied, only when accepts holds at that prefix", "whether the entry is an ACCEPT, a REJECT
    ... or an observing lifecycle entry"). An admission's effect moves the head to ``C_n``; a fencing absorption's
    to ``F_k``; an absorption's to its ``obs``. A definite "no" leaves the head (the entry is corrupt, R116)."""

    head, effect, heads = entries[0]["E"], None, []
    for x in entries[1:]:
        obs = x.get("obs")
        if x["kind"] == "ABSORPTION":
            head = x["fence"][1] if x.get("fence") else obs
            effect = (x["fence"][0], x["fence"][1], "fence") if x.get("fence") else None
        else:
            moves = obs is not None and obs != head and accepts(g, effect, head, obs, reading) \
                and (reading != "admission_only" or x["kind"] == "ACCEPT")
            if moves:
                head = obs
            if obs is not None:
                effect = None  # the first later entry carrying obs reconciles the effect (§22.2)
            if x["kind"] == "ACCEPT" and x.get("C") not in (None, head):
                effect, head = (head, x["C"], "admission"), x["C"]
        heads.append(head)
    return heads


def e_becomes_obs(reading: str = "settled"):
    """Admission ``n`` (``B -> C``), then a ``REJECT``, an observing lifecycle entry and an ``ACCEPT``, each the first
    later entry carrying an equivalent publication ``Q`` of ``n``: the head becomes ``Q`` in each case (§22.2's second
    row, "any entry"). And a fence effect ``(B, F)``: a commit ``L`` with ``tree(B)`` on ``B`` (a fence's lookalike)
    is not accepted, while ``F`` itself is ``E`` (I9: "for a fence effect only F_k itself counts"); a records-only
    head accepts nothing but ``E``."""

    g = Graph()
    g.add("B", {"a": "0"})
    g.add("C", {"a": "1"}, "B")
    g.add("Q", {"a": "1"}, "B")
    g.add("F", {"a": "0"}, "B")
    g.add("L", {"a": "0"}, "B")
    heads = []
    for kind in ("REJECT", "LIFECYCLE", "ACCEPT"):
        entries = [{"E": "B"}, {"kind": "ACCEPT", "obs": "B", "C": "C"}, {"kind": kind, "obs": "Q"}]
        heads.append(fold(entries, g, reading)[-1])
    fence = ("B", "F", "fence")
    return (tuple(heads), accepts(g, fence, "F", "L", reading), accepts(g, fence, "F", "F", reading),
            accepts(g, None, "B", "Q", reading))


# --------------------------------------------------------------------- I5's branches through the entry and readback


def merge3(base: dict, head: dict, cand: dict) -> dict | None:
    out = {}
    for path in sorted(set(base) | set(head) | set(cand)):
        b, h, c = base.get(path), head.get(path), cand.get(path)
        if h == c:
            v = h
        elif h == b:
            v = c
        elif c == b:
            v = h
        else:
            return None  # a conflict: no frame (§7.4)
        if v is not None:
            out[path] = v
    return out


def icommit(g: Graph, x: tuple[str, str], h: str) -> tuple[str, str] | None:
    """I5: ``H`` if the merge is ``tree(H)`` (an empty change, tested first); ``C`` if ``H = B``; otherwise the merge
    commit ``C'`` on ``[H, C]``, its identity a function of ``(ledger_id, X, H)`` and the trees alone."""

    b, c = x
    merged = merge3(g.tree(b), g.tree(h), g.tree(c))
    if merged is None:
        return None
    if merged == g.tree(h):
        return "empty", h
    if h == b:
        return "unmoved", c
    name = f"ssds integrate demo {x} onto {h}"
    if name not in g.commits:
        g.add(name, merged, h, c)
    return "merge", name


def entry_of(g: Graph, x: tuple[str, str], h: str) -> dict:
    """I8's entry: ``base_commit = B_n``, ``admitted_commit = C_n``, ``integrates = id(Y)`` (``id(X)`` on the empty
    and unmoved branches, ``id(X')`` on the merge branch, with ``X' = (H, C')``)."""

    branch, c_n = icommit(g, x, h)
    y = x if branch in ("empty", "unmoved") else (h, c_n)
    return {"base": h, "admitted": c_n, "integrates": y, "branch": branch}


def readback(g: Graph, submitted: list[tuple[str, str]], entry: dict, declared: dict, reading: str = "settled"):
    """I5 and R97: derivation identifies ``X`` as the submitted transformation for which either ``id(X) =
    integrates`` (the empty and unmoved branches) or ``icommit_spec(X, B').id = C'`` and ``id(B', C') = integrates``
    (the merge branch), "read from the spec Derivation computes, never from the commit"; an entry naming a submitted
    ``X`` whose ``admitted_commit`` is not that spec's ``C_n`` is corrupt, and so is one no submission's spec yields.
    ``declared`` maps a declared ``X'`` to its ``X`` (a declaring record); ``declaring_record_only`` reads ``X'`` only
    through one (``transformation_of`` before R97)."""

    y = entry["integrates"]
    if y in submitted:
        spec = icommit(g, y, entry["base"])
        return y if spec is not None and spec[1] == entry["admitted"] and spec[0] != "merge" else "CORRUPT"
    if y in declared:
        return declared[y]
    if reading == "declaring_record_only":
        return "CORRUPT"
    for x in submitted:
        spec = icommit(g, x, entry["base"])
        if spec is not None and spec[0] == "merge" and spec[1] == entry["admitted"] and (entry["base"], spec[1]) == y:
            return x
    return "CORRUPT"


def branches(reading: str = "settled"):
    """I5's three branches, each through I8's entry and its readback: an empty drift candidate at ``H = B``
    (``tree(C) = tree(B)``, ``C != B``: "C_n = B_n, as §10.4 says, and not C"); an unmoved one; a merge at a moved
    head with no record declaring ``X'``; then a forged merge entry and an unmoved entry whose ``admitted_commit`` is
    not its spec's ``C_n`` (R97: corrupt)."""

    g = Graph()
    g.add("B", {"a": "0", "b": "0"})
    g.add("E", {"a": "0", "b": "0"}, "B")  # an empty drift candidate
    g.add("C", {"a": "1", "b": "0"}, "B")
    g.add("H", {"a": "0", "b": "1"}, "B")  # the head moved on another path
    empty, unmoved = ("B", "E"), ("B", "C")
    submitted = [empty, unmoved]
    out = []
    for x, h in ((empty, "B"), (unmoved, "B"), (unmoved, "H")):
        e = entry_of(g, x, h)
        out.append((e["branch"], e["admitted"] == {"empty": h, "unmoved": x[1]}.get(e["branch"], e["admitted"]),
                    e["integrates"] == x, readback(g, submitted, e, {}, reading)))
    merged = entry_of(g, unmoved, "H")
    forged = {**merged, "integrates": ("H", "C")}
    mismatched = {**entry_of(g, unmoved, "B"), "admitted": "H"}
    out.append(readback(g, submitted, forged, {}, reading))
    out.append(readback(g, submitted, mismatched, {}, reading))
    return tuple(out)


# ------------------------------------------------------------------------------------------------------- the cases

CASES = [
    S5Case("c24_deep_equivalent_is_overtaken",
           "I9's 'Equivalence below obs' with C24 (a) (SD-170; F43): an equivalent publication below an obs that "
           "neither is nor reaches C_n is not searched, so n reads OVERTAKEN; step 9 and the table's second row, "
           "with the equivalent publication equal to obs, are decided exactly: PUBLISHED",
           (OVERTAKEN, PUBLISHED),
           {"settled": deep_equivalent, "deep_search": lambda: deep_equivalent("deep_search")},
           {"deep_search": "C24 (a), F43: 'a deeper equivalent publication ... is not searched, so such an admission "
                           "reads OVERTAKEN'"}),
    S5Case("the_takeover_instant",
           "R102: the wait runs from this incarnation's first observation (50 s), held per effect and not restarted "
           "by later calls, so it fences at 350 s; a restarted process is a new incarnation and starts again (200 s, "
           "fencing at 500 s); no fence comes earlier than §22.3's 300 s after n",
           (350.0, 500.0, True),
           {"settled": takeover_instant, "restarted_by_calls": lambda: takeover_instant("restarted_by_calls"),
            "inherited": lambda: takeover_instant("inherited")},
           {"restarted_by_calls": "R102: 'It is not restarted by later calls'",
            "inherited": "R102: 'A restarted process is a new incarnation and starts again'; §22.3: 'A restarted "
                         "process is a new incarnation'"}),
    S5Case("e_becomes_obs_and_its_refusal_for_a_fence_effect",
           "§22.2's second row, 'any entry ... E becomes obs (same tree)', and R100 (re-check M3): a REJECT, an "
           "observing lifecycle entry and an ACCEPT each move the head to the equivalent publication; I9: a fence "
           "effect has no equivalent publication, so a commit with tree(B_n) on B_n is refused while F_k is E; a "
           "records-only head has no equivalence question",
           (("Q", "Q", "Q"), False, True, False),
           {"settled": e_becomes_obs, "fence_equivalence": lambda: e_becomes_obs("fence_equivalence"),
            "admission_only": lambda: e_becomes_obs("admission_only")},
           {"fence_equivalence": "I9 (re-check NB2, probe p4): 'a fence effect has no equivalent publication'",
            "admission_only": "§22.2: 'any entry, including the next admission'; R100: 'whether the entry is an "
                              "ACCEPT, a REJECT ... or an observing lifecycle entry'"}),
    S5Case("i5_branches_through_the_entry_and_the_readback",
           "I5, I8, R97: empty (C_n = B_n, integrates id(X)), unmoved (C_n = C, integrates id(X)) and merge "
           "(C_n = C', integrates id(X')), each read back to its X, the merge branch with no declaring record "
           "included; a forged merge entry and an unmoved entry whose admitted_commit is not its spec's C_n are "
           "corrupt",
           (("empty", True, True, ("B", "E")), ("unmoved", True, True, ("B", "C")),
            ("merge", True, False, ("B", "C")), "CORRUPT", "CORRUPT"),
           {"settled": branches, "declaring_record_only": lambda: branches("declaring_record_only")},
           {"declaring_record_only": "R97: 'An accepted admission whose integrates names no submitted transformation "
                                     "and no declared rebase is read back'"}),
]
