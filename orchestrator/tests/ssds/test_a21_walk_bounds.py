"""A-8's equivalence-hop attribution on large and cyclic hop graphs (REREVIEW/A20/A21 detailing revision 3h; the
Codex Sol recheck's "Equivalence path limit", ``scratch-l9-2026-11-20/7b0-slice2/CODEX-RR-RECHECK.md``).

``Support.carrying_equivalences`` names the covering equivalence hops at ``P`` that carry a ``content`` entry's ``P``
(§4.4's widest path). The earlier form enumerated every simple path recursively, so its work grew with the number of
paths (exponential in the hops) and its call depth with the path length. It is now one forward and one backward
search. Admission bounds no hop's direction, so the hop graph can be cyclic; both cells are signed through the real
Admission (``_a21_fixture.Ledger``) and read from the real ``Support`` and ``blocked`` owners.

- ``Ladder``: a chain of 30 rungs with two covering hops between each pair of revisions, so the number of paths
  doubles per rung. Every hop carries, both A21 subjects are named, and the query completes.
- ``Cycles``: hops back into the entry's revision and out of the current revision lie on no path and are not named;
  an interior back hop lies on a walk but on no simple path and is named, the reading the detailing author chose
  (detailing §11 item 16).
"""
from ssds.derivation import F, P, queries

from ._a21_fixture import LEGACY, UNGOVERNED, Ledger, native, path_unit
from ._fixtures import record
from ._scenario import attested, content, validity

THROUGH = "provisional through {}: no acting acceptance (A21 term ({}))"


def a21_lines(reasons):
    return [r for r in reasons if "A21 term" in r]


class Chain(Ledger):
    """``code`` (NATIVE) is accepted with a ``MIGRATION`` content entry on ``c2``'s first revision; ``c2`` then moves
    ``RUNGS`` times. ``guide`` and the other ``UNITS`` of kind D3 are LEGACY, never imported (term (1), P)."""

    RUNGS = 0
    UNITS = path_unit("c2")
    FILES = {"c2.md": "c2 0\n"}

    def chain(self):
        """The accepted ``j`` and ``c2``'s revisions, first to current."""
        revs = [self.d().s.cur("c2")]
        j = self.accept("code", content("c2", revs[0], "MIGRATION"))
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

    def carriers(self, j, revs):
        d = self.d()
        return d.carrying_equivalences("c2", revs[0], "MIGRATION", lambda n: d.values.get(n, F))


class Ladder(Chain):
    """30 rungs, two hops per rung (one relying on ``guide``, one on ``tt``): 2**30 paths from the first revision to
    the current one. The recursive form makes 2**(n+1) - 1 calls for n rungs (measured on this history in the build
    record: 2,097,151 calls and 1.6 s at 20 rungs, four times longer per two rungs), so about half an hour per query
    here; this one makes two linear searches."""

    RUNGS = 30
    UNITS = Chain.UNITS + path_unit("tt", kind="D3")
    FILES = {**Chain.FILES, "tt.md": "tt\n"}
    MODES = {"guide": LEGACY, "tt": LEGACY, "code": native(), "c2": native(), "*": UNGOVERNED}

    def test_every_hop_of_a_ladder_carries_and_the_query_completes(self):
        j, revs = self.chain()
        rungs = [(self.hop(a, b, "guide"), self.hop(a, b, "tt")) for a, b in zip(revs, revs[1:])]
        self.hops(*[h for rung in rungs for h in rung])
        d = self.d()
        self.assertEqual((d.current(j["id"]), d.valid("code"), d.reliance("code")), (P, P, None))
        self.assertEqual([d.current(h["id"]) for rung in rungs for h in rung], [P] * (2 * self.RUNGS))
        order = [q for q in d.equivalences("c2")]
        self.assertEqual(self.carriers(j, revs), [("current", q) for q in order])
        self.assertEqual(sorted(order), sorted(h["id"] for rung in rungs for h in rung))
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]),
                         [THROUGH.format("guide", 1), THROUGH.format("tt", 1)])


class Cycles(Chain):
    """Three rungs ``r0 -> r1 -> r2 -> r3`` relying on ``guide``, and three back hops, each relying on its own
    LEGACY subject: ``r1 -> r0`` (``back``, into the entry's revision), ``r3 -> r2`` (``out``, out of the current
    revision) and ``r2 -> r1`` (``loop``, an interior cycle). ``back`` and ``out`` lie on no walk the criterion
    admits and are not named. ``loop`` lies on the walk ``r0 r1 r2 r1 r2 r3`` but on no simple path; it is named
    (the reading the detailing author chose, detailing §11 item 16; the recursive form did not name it)."""

    RUNGS = 3
    UNITS = Chain.UNITS + "".join(path_unit(u, kind="D3") for u in ("back", "out", "loop"))
    FILES = {**Chain.FILES, "back.md": "back\n", "out.md": "out\n", "loop.md": "loop\n"}
    MODES = {"guide": LEGACY, "back": LEGACY, "out": LEGACY, "loop": LEGACY, "code": native(), "c2": native(),
             "*": UNGOVERNED}

    def test_back_hops_at_the_ends_are_not_named_and_an_interior_cycle_is(self):
        j, (r0, r1, r2, r3) = self.chain()
        forward = self.hops(self.hop(r0, r1, "guide"), self.hop(r1, r2, "guide"), self.hop(r2, r3, "guide"))
        back, out, loop = self.hops(self.hop(r1, r0, "back"), self.hop(r3, r2, "out"), self.hop(r2, r1, "loop"))
        d = self.d()
        self.assertEqual([d.current(h["id"]) for h in (*forward, back, out, loop)], [P] * 6)
        self.assertEqual((d.current(j["id"]), d.valid("code")), (P, P))
        named = {q for _, q in self.carriers(j, (r0, r1, r2, r3))}
        self.assertEqual(named, {h["id"] for h in forward} | {loop["id"]})
        self.assertEqual(a21_lines(queries.blocked(self.w(), "code")["reasons"]),
                         [THROUGH.format("guide", 1), THROUGH.format("loop", 1)])
