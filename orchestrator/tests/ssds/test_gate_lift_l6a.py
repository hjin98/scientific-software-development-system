"""Gate-lift plan L6a: the S0 fence facts (plan §4.8, R77-R79; catalogue §22.1-§22.3; integration design I10).

Integrations stay gated until L7, so these ledgers are hand-built: an integrating admission ``n`` (``B_n -> C_n``),
then fencing absorptions whose ``obs`` is ``B_n`` and whose fence section names ``{base: B_n, fence_commit: F_k}``.

Expected values come from the texts cited, never from the code under test.
"""

from __future__ import annotations

import unittest

from ._scenario import Scenario, agent, submit
from .test_lint import FILES, MANIFEST


def integrated() -> tuple[Scenario, int]:
    """A scenario whose last entry is an integrating admission with an effect: (scenario, its position)."""

    sc = Scenario(MANIFEST, dict(FILES))
    sc.integrate({"records.md": "# Records\nchanged\n"}, agent("maker"), "t-n")
    return sc, sc.position - 1


def shape(sc: Scenario) -> list[int]:
    from ssds.derivation.publication import Publication

    return list(Publication(sc.derive().s.h).violations)


class FencedAdmission(unittest.TestCase):
    """R77: which admission a fencing absorption fences, from the ledger alone."""

    def fenced(self, sc: Scenario) -> dict[int, tuple[int, ...]]:
        return sc.derive().s.fences

    def test_a_fence_fences_the_admission_on_its_base(self) -> None:
        sc, n = integrated()
        sc.fence(n)
        self.assertEqual(self.fenced(sc), {n: (n + 1,)})

    def test_a_chain_of_fences_resolves_to_one_admission(self) -> None:
        """I9's "fence publisher paused": another incarnation fences again with a new fence commit."""

        sc, n = integrated()
        sc.fence(n)
        sc.fence(n, fences=2)
        self.assertEqual(self.fenced(sc), {n: (n + 1, n + 2)})

    def test_recovery_and_refused_requests_between_leave_n_fenced(self) -> None:
        """§22.1, §31.4: a null-``obs`` recovery entry leaves publication pending; a refused request observes
        ``B_n``. Neither settles ``n`` (revision 81: checks D4, B4)."""

        sc, n = integrated()
        base = sc.entries[n]["admission"]["base_commit"]
        sc.recovery()
        sc.observe(base)  # a plain absorption of B_n, then a refused request after it (revision 82, re-check B4)
        sc.refused()
        sc.fence(n)
        sc.recovery()
        sc.fence(n, fences=2)
        self.assertEqual(self.fenced(sc), {n: (n + 4, n + 6)})
        self.assertEqual(shape(sc), [], "no entry-shape violation")

    def test_an_aba_readmission_is_fenced_as_itself(self) -> None:
        """The latest admission with an effect on the base is the one fenced (R77)."""

        sc, n = integrated()
        sc.fence(n)
        k = sc.position - 1
        sc.absorb({"other.txt": "away\n"})  # settles n
        base = sc.entries[n]["admission"]["base_commit"]
        sc.head, sc.files = base, {p: e.data.decode() for p, e in sc.trees[base].items()
                                   if p != ".ssds/manifest.toml"}
        sc.absorb({})  # the head returns to B_n's content
        sc.head = base
        sc.integrate({"records.md": "# Records\nagain\n"}, agent("maker"), "t-m")
        m = sc.position - 1
        sc.entries[m]["obs"] = base
        sc.entries[m]["admission"]["base_commit"] = base
        sc.fence(m)
        fences = self.fenced(sc)
        self.assertEqual(fences[n], (k,))
        self.assertEqual(fences[m], (sc.position - 1,))

    def test_malformed_sections_fence_nothing(self) -> None:
        """R77: ``obs`` other than the section's base; a base no admission with an effect has; an intervening
        settling entry; an intervening admission with an effect."""

        sc, n = integrated()
        sc.fence(n)
        sc.entries[-1]["obs"] = sc.entries[n]["admission"]["admitted_commit"]
        self.assertEqual(self.fenced(sc), {})

        sc, _ = integrated()
        sc.admit()  # a records-only admission: no effect
        sc.fence(sc.position - 1)
        self.assertEqual(self.fenced(sc), {})

        sc, n = integrated()
        sc.absorb({"other.txt": "away\n"})  # obs away from B_n
        sc.fence(n)
        self.assertEqual(self.fenced(sc), {})

        sc, n = integrated()
        sc.integrate({"other.txt": "next\n"}, agent("maker"), "t-o")  # another effect between
        sc.fence(n)
        self.assertEqual(self.fenced(sc), {})


class Settlement(unittest.TestCase):
    """R78, §22.3: settled iff some later admitted entry's ``obs`` is not ``B_n``; a null ``obs`` settles nothing."""

    def test_settlement(self) -> None:
        sc, n = integrated()
        base = sc.entries[n]["admission"]["base_commit"]
        sc.fence(n)
        self.assertFalse(sc.derive().s.settled(n), "the fence's own obs is B_n")
        sc.recovery()
        self.assertFalse(sc.derive().s.settled(n), "a null obs settles nothing")
        sc.observe(base)
        sc.refused()
        self.assertFalse(sc.derive().s.settled(n), "an observation of B_n settles nothing")
        self.assertEqual(shape(sc), [])
        sc.fence(n, fences=2)
        self.assertFalse(sc.derive().s.settled(n), "across a chain of fences only an observation away settles")
        sc.refused()  # observes F_k, the head the last fence set
        self.assertTrue(sc.derive().s.settled(n))
        self.assertFalse(sc.derive(sc.position - 2).s.settled(n), "at a historical position, not yet")


class LateByPosition(unittest.TestCase):
    """R79: ``late(n)`` is read at the state's position; a historical view never sees a later observation."""

    def test_a_historical_view_does_not_see_a_later_late_publication(self) -> None:
        from ssds.derivation import consequences
        from ssds.derivation.publication import Publication

        sc, n = integrated()
        base = sc.entries[n]["admission"]["base_commit"]
        candidate = sc.entries[n]["admission"]["admitted_commit"]
        sc.fence(n)
        k = sc.position - 1
        sc.refused()  # observes F_k: settles n; the first later obs is not C_n: OVERTAKEN
        sc.absorb({})
        sc.entries[-1]["obs"] = candidate  # C_n lands after all
        sc.head = candidate

        def ancestry(a: str, b: str) -> bool:
            return a == b or (a == base and b in (candidate, sc.entries[k]["absorption"]["fence"]["fence_commit"]))

        from ._fixtures import chain_of

        chain = chain_of("demo", sc.entries, sc.objects)
        last = len(sc.entries) - 1
        whole = consequences(chain, sc.trees.__getitem__, ancestry=ancestry)
        self.assertIn(n, Publication(whole.h).late)
        self.assertIn("LATE_PUBLICATION", [f.code for f in whole.findings])
        before = consequences(chain, sc.trees.__getitem__, last - 1, ancestry=ancestry)
        self.assertNotIn("LATE_PUBLICATION", [f.code for f in before.findings])
        self.assertEqual(Publication(before.h, last - 1).late, ())


if __name__ == "__main__":
    unittest.main()
