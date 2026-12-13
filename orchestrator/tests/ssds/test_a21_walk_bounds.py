"""A-8's equivalence-hop attribution on large and cyclic hop graphs (REREVIEW/A20/A21 detailing revisions 3h-3j;
the Codex Sol recheck's "Equivalence path limit", ``scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-RECHECK.md``, and
SERIOUS CHALLENGE SC-A8-CYC, ``scratch-l9-2026-11-20/RR-FIX-CHECK3-CLAUDE.md``).

``Support.carrying_equivalences`` names the covering equivalence hops at ``P`` that lie on a path visiting no revision
twice from a ``content`` entry's revision to the current one (§4.4's widest path; SD-313's default through the chain
rule). The recursive form enumerated every such path, so its work grew with the number of paths (exponential in the
hops). Admission bounds no hop's direction, so the hop graph can be cyclic, and deciding whether a hop lies on such a
path is then NP-hard in general. The form built here (SC-A8-CYC's option (c), decided by SD-315, item 163)
decides a graph without an interior cycle in linear time. Otherwise it searches exactly under
``EQUIVALENCE_STEP_BUDGET``, one budget per query shared by all its searches (revision 3j, the recheck's B1,
``scratch-l9-2026-11-20/RR-FIX-RECHECK4-CLAUDE.md``); when the budget runs out it names only certified hops, and
``blocked`` shows ``BUDGET_STOP_LINE``.

- ``ExactSearch`` (no ledger): ``simple_path_hops`` against brute-force path enumeration on seeded random multigraphs,
  and the budget path on the adversarial graph ``BudgetStop`` admits.
- ``Ladder``: 30 rungs with two covering hops each (2**30 paths). Every hop carries and both A21 subjects are named;
  the attribution finishes within a wall-clock pin and takes the linear path (no search step).
- ``Cycles``: back hops into the entry's revision, out of the current revision and on an interior cycle lie on no
  such path and are not named; the exact search decides it within the budget.
- ``BudgetStop``: a gated subject whose acceptance is carried through an adversarial cyclic hop graph. The search
  stops at its budget: only certified hops are named, the hops on the cycle are not, and the marker line is shown by
  ``blocked`` and in a signed gate core that Admission rebuilds and admits.
- ``QueryBudget``: four acceptances of the gated subject each read one search on that graph from a different
  revision. One query spends at most the budget across all four, finishes within a time pin, names only certified
  hops, shows the marker, reuses a repeated read, and its signed core is admitted.
- ``ExactSearch``'s late-certificate cell and ``LateCertificate`` (revision 3m, the final check's B1): a pair whose
  share ran out in the second pass and that a later pair's path certified is decided, so the result is complete and
  no marker line is shown, by ``blocked`` or in a signed core.

The ledger cells are signed through the real Admission (``_a21_fixture.Ledger``) and read from the real ``Support``,
``blocked`` and gate-core owners.
"""
import json
import random
import signal
from contextlib import contextmanager
from unittest import TestCase

from ssds.derivation import F, P, queries

from ._a21_fixture import LEGACY, UNGOVERNED, Ledger, native, path_unit
from ._fixtures import record
from ._gate_decisions import Decisions
from ._scenario import attested, content, validity

THROUGH = "provisional through {}: no acting acceptance (A21 term ({}))"


def a21_lines(reasons):
    return [r for r in reasons if "A21 term" in r]


def marker(unit):
    from ssds.derivation.queries import BUDGET_STOP_LINE

    return BUDGET_STOP_LINE.format(unit)


class Overran(Exception):
    pass


@contextmanager
def within(seconds):
    """Fail the block when it runs longer than ``seconds`` of wall-clock time (main thread, POSIX timer)."""

    def overran(*_):
        raise Overran(f"ran longer than {seconds} s")

    previous = signal.signal(signal.SIGALRM, overran)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def fibonacci_graph(m):
    """Revision indexes ``0 .. m+3``: ``i -> i+1`` (``s``) and ``i -> i+2`` (``k``) up to ``m``, so ``0 .. m`` has a
    Fibonacci number of paths; a cycle ``m -> m+1 -> m+2 -> m`` (``c1``-``c3``) and ``m -> m+3`` (``end``) to the
    current revision. Every hop but the cycle's lies on a path visiting no revision twice. Deciding that ``c1`` and
    ``c2`` lie on none searches every path from ``0`` to ``m``. Returns ``(hops as (name, from, to), cycle names)``."""

    hops = [(f"s{i}", i, i + 1) for i in range(m)] + [(f"k{i}", i, i + 2) for i in range(m - 1)]
    hops += [("c1", m, m + 1), ("c2", m + 1, m + 2), ("c3", m + 2, m), ("end", m, m + 3)]
    return hops, {"c1", "c2", "c3"}


#: Revision 3m's late certificate, from ``r2`` to ``r1`` (found by a seeded search over small multigraphs for a
#: result the pre-3m completion flag got wrong; the build record keeps the search). ``q3`` runs into the entry's
#: revision and is dropped; ``r0 -> r3 -> r0`` is the interior cycle, so ``q5`` lies on no path visiting no revision
#: twice. In the second pass ``r3 -> r1`` runs out of its 5-step share before ``r0 -> r3`` certifies it.
LATE = [("q0", "r2", "r0"), ("q1", "r3", "r1"), ("q2", "r0", "r3"), ("q3", "r3", "r2"), ("q4", "r0", "r1"),
        ("q5", "r3", "r0")]
LATE_BUDGET = 26


def brute_force(hops, rev, current):
    """Every hop on a path ``rev .. current`` visiting no revision twice, by enumeration."""

    out, adjacent = set(), {}
    for q, a, b in hops:
        adjacent.setdefault(a, []).append((q, b))
    stack = [(rev, (rev,), ())]
    while stack:
        at, path, used = stack.pop()
        if at == current:
            out.update(used)
            continue
        for q, b in adjacent.get(at, ()):
            if b not in path:
                stack.append((b, path + (b,), used + (q,)))
    return out


class ExactSearch(TestCase):
    """``simple_path_hops`` alone. Claim limit: a pure function of the hop tuples; the ledger cells below carry it
    through the real owners."""

    def test_the_search_is_exact_on_random_multigraphs(self):
        """4,000 seeded multigraphs, 3-8 revisions, 4-20 hops (parallel, opposite and self hops), random ends and a
        random asked subset: the result equals brute-force enumeration and the budget is never reached."""
        from ssds.derivation.support import simple_path_hops

        rng, searched = random.Random(313), 0
        for _ in range(4000):
            revs = [f"r{i}" for i in range(rng.randint(3, 8))]
            hops = [(f"q{i}", rng.choice(revs), rng.choice(revs)) for i in range(rng.randint(4, 20))]
            rev, current = rng.sample(revs, 2)
            wanted = {q for q, _, _ in hops if rng.random() < 0.8}
            got, complete, steps = simple_path_hops(hops, rev, current, wanted)
            self.assertTrue(complete)
            self.assertEqual(got, brute_force(hops, rev, current) & wanted, (hops, rev, current))
            searched += steps > 0
        self.assertGreater(searched, 300, "enough graphs with an interior cycle reach the exact search")

    def test_the_budget_stop_names_only_certified_hops(self):
        """The graph ``BudgetStop`` admits (``fibonacci_graph(22)``): under the module budget the search stops
        (``complete`` is false) having certified every hop off the cycle and none on it, and spends at most the
        budget; with an unbounded budget it decides the same set completely, at more than twice the budget."""
        from ssds.derivation.support import EQUIVALENCE_STEP_BUDGET, simple_path_hops

        hops, cycle = fibonacci_graph(BudgetStop.STEPS)
        last = max(b for _, _, b in hops)
        wanted = {q for q, _, _ in hops}
        exact = brute_force(hops, 0, last)
        self.assertEqual(exact, wanted - cycle)
        got, complete, steps = simple_path_hops(hops, 0, last, wanted)
        self.assertEqual((got, complete), (exact, False))
        self.assertLessEqual(steps, EQUIVALENCE_STEP_BUDGET)
        got, complete, steps = simple_path_hops(hops, 0, last, wanted, budget=10 ** 8)
        self.assertEqual((got, complete), (exact, True))
        self.assertGreater(steps, 2 * EQUIVALENCE_STEP_BUDGET, "the margin over the budget")

    def test_the_second_pass_decides_what_one_pass_leaves_open(self):
        """Revision 3j's second pass (undecided pairs get the budget the first pass left), pinned on its own (the
        recheck's N1): ``fibonacci_graph(17)`` completes exactly within the module budget, which a single pass does
        not. The pass rule shapes signed output (the marker line), so a change to it must show here."""
        from ssds.derivation.support import EQUIVALENCE_STEP_BUDGET, simple_path_hops

        hops, cycle = fibonacci_graph(17)
        last = max(b for _, _, b in hops)
        wanted = {q for q, _, _ in hops}
        got, complete, steps = simple_path_hops(hops, 0, last, wanted)
        self.assertEqual((got, complete), (brute_force(hops, 0, last), True))
        self.assertLessEqual(steps, EQUIVALENCE_STEP_BUDGET)

    def test_a_pair_certified_after_its_share_ran_out_is_decided(self):
        """Revision 3m (the final check's B1): on ``LATE`` with a budget of ``LATE_BUDGET`` steps, pair ``r3 -> r1``
        runs out of its share in both passes, and in the second pass the later pair ``r0 -> r3`` finds the path
        ``r2 r0 r3 r1``, which certifies it. Every asked pair is then decided, so the result is complete and exact,
        and the reversed hop order (which certifies ``r3 -> r1`` before it is visited) gives the same certified set
        and completion. The pre-3m flag, which read the second pass's list of exhausted pairs and not the
        certificates, gave ``complete`` false here and true in the reversed order."""
        from ssds.derivation.support import simple_path_hops

        wanted = {q for q, _, _ in LATE}
        exact = brute_force(LATE, "r2", "r1")
        self.assertEqual(exact, {"q0", "q1", "q2", "q4"})
        got, complete, steps = simple_path_hops(LATE, "r2", "r1", wanted, LATE_BUDGET)
        self.assertEqual((got, complete, steps), (exact, True, LATE_BUDGET), "the whole budget is spent")
        got_r, complete_r, _ = simple_path_hops(LATE[::-1], "r2", "r1", wanted, LATE_BUDGET)
        self.assertEqual((got_r, complete_r), (got, complete), "the reversed hop order")


class Chain(Ledger):
    """A NATIVE subject is accepted with a ``MIGRATION`` content entry on ``c2``'s first revision; ``c2`` then moves
    ``RUNGS`` times. ``guide`` and the other ``UNITS`` of kind D3 are LEGACY, never imported (term (1), P)."""

    RUNGS = 0
    UNITS = path_unit("c2")
    FILES = {"c2.md": "c2 0\n"}

    def chain(self, subject="code"):
        """The accepted ``j`` and ``c2``'s revisions, first to current."""
        revs = [self.d().s.cur("c2")]
        j = self.accept(subject, content("c2", revs[0], "MIGRATION"))
        for i in range(1, self.RUNGS + 1):
            self.move("c2.md", f"c2 {i}\n")
            revs.append(self.d().s.cur("c2"))
        self.assertEqual(len(set(revs)), self.RUNGS + 1)
        self.assertEqual(self.d().current(j["id"]), F, "no equivalence yet")
        return j, revs

    def hop(self, source, to, on):
        d = self.d()
        return record("EQUIVALENCE", target={"unit": "c2", "from": source, "to": to, "class": "MIGRATION"},
                      actor=self.human(), outcome="EQUIVALENT", basis=[validity(on, d.s.cur(on))])

    def hops(self, *hops):
        """Admit the hops in one signed request, each with its non-authorship attestation."""
        self.took(*[r for h in hops for r in attested(h)])
        return hops

    def carriers(self, revs):
        d = self.d()
        return d.carrying_equivalences("c2", revs[0], "MIGRATION", lambda n: d.values.get(n, F))

    def search(self, revs):
        """``simple_path_hops`` on the admitted hops at ``P`` or above, all asked: ``(certified, complete, steps)``."""
        from ssds.derivation.support import simple_path_hops

        d = self.d()
        hops = [(q, d.s.record(q)["target"]["from"], d.s.record(q)["target"]["to"]) for q in d.equivalences("c2")
                if d.values.get(("current", q), F) >= P]
        return simple_path_hops(hops, revs[0], revs[-1], {q for q, _, _ in hops})


class Ladder(Chain):
    """30 rungs, two hops per rung (one relying on ``guide``, one on ``tt``): 2**30 paths from the first revision to
    the current one. The recursive form makes 2**(n+1) - 1 calls for n rungs (measured on this history in the build
    record: 2,097,151 calls and 1.6 s at 20 rungs, four times longer per two rungs), so about half an hour here. The
    bound pin (the check's N1): the attribution finishes within 10 s of wall-clock time, and the graph has no
    interior cycle, so it takes the linear path with no search step."""

    RUNGS = 30
    UNITS = Chain.UNITS + path_unit("tt", kind="D3")
    FILES = {**Chain.FILES, "tt.md": "tt\n"}
    MODES = {"guide": LEGACY, "tt": LEGACY, "code": native(), "c2": native(), "*": UNGOVERNED}

    def test_every_hop_of_a_ladder_carries_within_the_bound(self):
        j, revs = self.chain()
        rungs = [(self.hop(a, b, "guide"), self.hop(a, b, "tt")) for a, b in zip(revs, revs[1:])]
        self.hops(*[h for rung in rungs for h in rung])
        d = self.d()
        self.assertEqual((d.current(j["id"]), d.valid("code"), d.reliance("code")), (P, P, None))
        self.assertEqual([d.current(h["id"]) for rung in rungs for h in rung], [P] * (2 * self.RUNGS))
        order = [q for q in d.equivalences("c2")]
        with within(10):
            named = self.carriers(revs)
        self.assertEqual(named, [("current", q) for q in order])
        self.assertEqual(sorted(order), sorted(h["id"] for rung in rungs for h in rung))
        self.assertEqual(self.search(revs), (set(order), True, 0), "the linear path: no search step")
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]),
                         [THROUGH.format("guide", 1), THROUGH.format("tt", 1)])


class Cycles(Chain):
    """Three rungs ``r0 -> r1 -> r2 -> r3`` relying on ``guide``, and three back hops, each relying on its own
    LEGACY subject: ``r1 -> r0`` (``back``, into the entry's revision), ``r3 -> r2`` (``out``, out of the current
    revision) and ``r2 -> r1`` (``loop``, an interior cycle). None of the three lies on a path that visits no
    revision twice, so none is named and their subjects get no line (revision 3i, SC-A8-CYC's option (c); the
    revision 3h walk reading named ``loop``). The interior cycle sends the graph to the exact search, which decides
    it within the budget, so no marker line is shown."""

    RUNGS = 3
    UNITS = Chain.UNITS + "".join(path_unit(u, kind="D3") for u in ("back", "out", "loop"))
    FILES = {**Chain.FILES, "back.md": "back\n", "out.md": "out\n", "loop.md": "loop\n"}
    MODES = {"guide": LEGACY, "back": LEGACY, "out": LEGACY, "loop": LEGACY, "code": native(), "c2": native(),
             "*": UNGOVERNED}

    def test_back_hops_are_not_named_and_the_exact_search_decides_the_cycle(self):
        j, (r0, r1, r2, r3) = self.chain()
        forward = self.hops(self.hop(r0, r1, "guide"), self.hop(r1, r2, "guide"), self.hop(r2, r3, "guide"))
        back, out, loop = self.hops(self.hop(r1, r0, "back"), self.hop(r3, r2, "out"), self.hop(r2, r1, "loop"))
        d = self.d()
        self.assertEqual([d.current(h["id"]) for h in (*forward, back, out, loop)], [P] * 6)
        self.assertEqual((d.current(j["id"]), d.valid("code")), (P, P))
        named = {h["id"] for h in forward}
        self.assertEqual(self.carriers((r0, r1, r2, r3)),
                         [("current", q) for q in d.equivalences("c2") if q in named], "in ledger order")
        certified, complete, steps = self.search((r0, r1, r2, r3))
        self.assertEqual((certified, complete), ({h["id"] for h in forward}, True))
        self.assertGreater(steps, 0, "the interior cycle reaches the exact search")
        reasons = queries.blocked(self.w(), "code")["reasons"]
        self.assertEqual(a21_lines(reasons), [THROUGH.format("guide", 1)])
        self.assertNotIn(marker("c2"), reasons)


class Adversarial(Decisions, Chain):
    """``guide`` (D3, NATIVE) is gated (``test_a21_reliance.Gated``'s policy: two holders); ``c2`` moves ``RUNGS``
    times and carries ``fibonacci_graph(STEPS)`` over its revisions: the path hops and ``end`` rely on ``tt``, the
    cycle's three hops on ``loop`` (both D3, LEGACY, term (1)). A first QUALIFIED decision makes ``guide`` P; the second
    holder's QUALIFIED ACCEPT is prepared by the production composition, signed, and admitted by Admission, which
    rebuilds its core (``gate_reference_diagnostics``)."""

    STEPS = 22
    RUNGS = STEPS + 3
    SUBJECT, gate_frame = "guide", False
    UNITS = Chain.UNITS + path_unit("tt", kind="D3") + path_unit("loop", kind="D3")
    FILES = {**Chain.FILES, "tt.md": "tt\n", "loop.md": "loop\n"}
    MODES = {"guide": native(), "code": LEGACY, "tt": LEGACY, "loop": LEGACY, "c2": native(), "*": UNGOVERNED}

    def policy(self):
        text = super().policy()
        head = f'[domains.D3]\nacceptors = ["{self.human()}"]\ncutover_holders = ["{self.human()}"]\n'
        assert head in text
        return text.replace(head, head + 'gates = ["ordinary"]\n'
                            f'gate_holders = ["{self.human()}", "{self.human_b()}"]\n')

    def finding(self):
        if not hasattr(self, "_finding"):
            rec = record("FINDING", target={"units": ["guide"]}, actor=self.human(), fields={"materiality": "ROUTINE"})
            self._finding = self.took(rec)
        return self._finding

    def graph(self, revs):
        """Admit ``fibonacci_graph(STEPS)`` over ``revs`` and the first QUALIFIED decision; the hop ids off the cycle
        and on it."""
        graph, cycle = fibonacci_graph(self.STEPS)
        made = {name: self.hop(revs[a], revs[b], "loop" if name in cycle else "tt") for name, a, b in graph}
        self.hops(*made.values())
        self.admitted(self.decide(qualifying=[self.finding()["id"]]))
        self.assertEqual([self.d().current(h["id"]) for h in made.values()], [P] * len(made))
        return ({h["id"] for name, h in made.items() if name not in cycle},
                {h["id"] for name, h in made.items() if name in cycle})

    def signed_core(self):
        """The second holder's core's blocked reasons; the signed decision must be admitted."""
        shown = self.shown(qualifying=[self.finding()["id"]], actor=self.human_b())
        core = json.loads(shown["objects"][shown["records"][0]["target"]["core"]])
        signed = self.sign(shown, self.private_b, self.human_b())
        got = self.admit(signed)
        self.assertEqual((got.decision, got.admitted, got.refused), ("ACCEPT", (signed["records"][0]["id"],), ()),
                         got)
        return core["adverse_and_states"]["blocked"]["reasons"]


class BudgetStop(Adversarial):
    """``guide``'s acceptance ``j`` has a ``MIGRATION`` content entry on ``c2``'s first revision. The exact search
    stops at its budget: every hop off the cycle is certified and named, none on it is, ``tt`` is named and ``loop``
    is not, and ``blocked`` and the signed core end with the marker line. The recursive form names the same hops with
    no marker line, so it fails here."""

    def test_a_stopped_search_names_certified_hops_and_shows_the_marker_in_a_signed_core(self):
        from ssds.derivation.support import BUDGET_STOP

        j, revs = self.chain("guide")
        off_cycle, _ = self.graph(revs)
        d = self.d()
        self.assertEqual((d.current(j["id"]), d.valid("guide"), d.reliance("guide")), (P, P, None))
        self.assertEqual(self.search(revs)[:2], (off_cycle, False))
        self.assertEqual(self.carriers(revs), [("current", q) for q in d.equivalences("c2") if q in off_cycle]
                         + [(BUDGET_STOP, "c2")])
        reasons = queries.blocked(self.w(), "guide")["reasons"]
        self.assertEqual((a21_lines(reasons), reasons[-1]), ([THROUGH.format("tt", 1)], marker("c2")))
        core_reasons = self.signed_core()
        self.assertEqual((a21_lines(core_reasons), core_reasons[-1]), ([THROUGH.format("tt", 1)], marker("c2")))


class QueryBudget(Adversarial):
    """One step budget per query (detailing §11 item 16, revision 3j; the recheck's B1). ``guide`` has ``ENTRIES``
    acceptances, one made at each of ``c2``'s first revisions with a ``MIGRATION`` content entry on it, so one
    ``blocked`` query reads ``ENTRIES`` distinct ``(c2, rev, MIGRATION)`` searches, each of which alone needs more than
    the budget. Pinned, through the real ``blocked`` and gate-core owners:
    - the searches of one query spend at most ``EQUIVALENCE_STEP_BUDGET`` steps in all: the first spends it and the
      other three stop at once with no step; the query finishes within 5 s of wall-clock time;
    - the marker line is shown, only certified hops are named (no hop on the cycle, so no ``loop`` line), and a
      repeated read in the same query spends nothing (the memo);
    - the signed core carries the same lines and Admission's rebuild admits it.
    M-per-call (each search with its own budget) spends ``ENTRIES`` times the budget and fails here."""

    ENTRIES = 4

    def test_one_query_spends_one_budget_across_its_searches(self):
        from ssds.derivation import support
        from ssds.derivation.support import BUDGET_STOP, EQUIVALENCE_STEP_BUDGET, SearchBudget

        revs, js = [self.d().s.cur("c2")], []
        for i in range(self.RUNGS + 1):
            if i:
                self.move("c2.md", f"c2 {i}\n")
                revs.append(self.d().s.cur("c2"))
            if i < self.ENTRIES:
                js.append(self.accept("guide", content("c2", revs[i], "MIGRATION")))
        off_cycle, on_cycle = self.graph(revs)
        d = self.d()
        self.assertEqual([d.current(j["id"]) for j in js], [P] * self.ENTRIES)
        self.assertEqual((d.valid("guide"), d.reliance("guide")), (P, None))

        searched = []
        original = support.simple_path_hops

        def counted(*args, **kw):
            got = original(*args, **kw)
            searched.append(got[2])
            return got

        support.simple_path_hops = counted
        try:
            budget = SearchBudget()
            nodes = [n for j in js for n in d.carrying_premises(j["id"], budget)]
            self.assertEqual(len(searched), self.ENTRIES)
            self.assertLessEqual(sum(searched), EQUIVALENCE_STEP_BUDGET, searched)
            self.assertEqual(searched[1:], [0] * (self.ENTRIES - 1), "the budget is spent: the rest stop at once")
            self.assertEqual(budget.spent, sum(searched))
            named = {q for kind, q in nodes if kind == "current" and q in off_cycle | on_cycle}
            self.assertTrue(named <= off_cycle and (BUDGET_STOP, "c2") in nodes, named & on_cycle)
            again = d.carrying_premises(js[0]["id"], budget)
            self.assertEqual((len(searched), again[-1]), (self.ENTRIES, (BUDGET_STOP, "c2")), "the memo: no search")
            searched.clear()
            with within(5):
                reasons = queries.blocked(self.w(), "guide")["reasons"]
            self.assertEqual(len(searched), self.ENTRIES)
            self.assertLessEqual(sum(searched), EQUIVALENCE_STEP_BUDGET, searched)
            self.assertEqual(searched[1:], [0] * (self.ENTRIES - 1), searched)
        finally:
            support.simple_path_hops = original
        self.assertEqual((a21_lines(reasons), reasons[-1]), ([THROUGH.format("tt", 1)], marker("c2")))
        core_reasons = self.signed_core()
        self.assertEqual((a21_lines(core_reasons), core_reasons[-1]), ([THROUGH.format("tt", 1)], marker("c2")))


class LateCertificate(Adversarial):
    """Revision 3m through the real owners: ``LATE`` admitted over ``c2``'s four revisions (``r2 r0 r3 r1``, first to
    current; every hop relies on ``tt``) and carrying ``guide``'s acceptance. With the query's budget set to
    ``LATE_BUDGET`` (a test-only setting of ``SearchBudget``'s default, read by the production ``blocked`` and gate-core
    owners and by Admission's rebuild), the search spends the whole budget and decides every asked pair, so
    ``carrying_equivalences`` names exactly the hops on a path visiting no revision twice with no ``BUDGET_STOP``
    node, and neither ``blocked`` nor the signed core (which Admission rebuilds and admits) shows the marker line.
    The pre-3m completion flag appended the node and showed the line here."""

    RUNGS = 3

    def test_a_late_certificate_shows_no_marker_in_a_signed_core(self):
        from unittest import mock

        from ssds.derivation.support import BUDGET_STOP, SearchBudget, simple_path_hops

        j, revs = self.chain("guide")
        at = dict(zip(("r2", "r0", "r3", "r1"), revs))
        made = {}
        for name, a, b in LATE:  # one request each, so ledger order is LATE's
            made[name] = self.hop(at[a], at[b], "tt")
            self.hops(made[name])
        self.admitted(self.decide(qualifying=[self.finding()["id"]]))
        d = self.d()
        self.assertEqual([d.current(h["id"]) for h in made.values()], [P] * len(made))
        self.assertEqual((d.current(j["id"]), d.valid("guide"), d.reliance("guide")), (P, P, None))
        ids = {h["id"]: name for name, h in made.items()}
        hops = [(q, d.s.record(q)["target"]["from"], d.s.record(q)["target"]["to"]) for q in d.equivalences("c2")]
        self.assertEqual([ids[q] for q, _, _ in hops], [name for name, _, _ in LATE], "ledger order is LATE's")
        named = {made[name]["id"] for name in ("q0", "q1", "q2", "q4")}
        search = simple_path_hops(hops, revs[0], revs[-1], set(ids), LATE_BUDGET)
        with mock.patch.object(SearchBudget.__init__, "__defaults__", (LATE_BUDGET,)):
            carriers = self.carriers(revs)
            reasons = queries.blocked(self.w(), "guide")["reasons"]
            core_reasons = self.signed_core()
        # all four observations first, so a failure shows each of them (the pre-3m flag gave False, True, True, True)
        self.assertEqual((search[1], (BUDGET_STOP, "c2") in carriers, marker("c2") in reasons,
                          marker("c2") in core_reasons), (True, False, False, False),
                         "complete; no BUDGET_STOP node; no marker in blocked; none in the signed core")
        self.assertEqual(search, (named, True, LATE_BUDGET), "the whole budget is spent")
        self.assertEqual(carriers, [("current", q) for q in d.equivalences("c2") if q in named])
        for shown in (reasons, core_reasons):
            self.assertEqual(a21_lines(shown), [THROUGH.format("tt", 1)])
