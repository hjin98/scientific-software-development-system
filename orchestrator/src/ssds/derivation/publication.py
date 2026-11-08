"""Publication classification and the entry-shape rule (catalogue §22.1-§22.2; Phase F step 6d, reading F43;
gate-lift plan §4.9, R100 and R104).

An entry has a publication effect ``(B, C)`` when it is an accepted admission with ``C_n ≠ B_n`` (``(B_n, C_n)``) or a
fencing absorption ``k`` of ``n`` (``(B_n, F_k)``; :func:`ssds.derivation.state.publication_effect`). A records-only
admission names ``C_n = B_n`` and is classified too, harmlessly. The first later entry carrying ``obs`` reconciles
an effect: ``PENDING`` while there is none. For an admission, ``PUBLISHED`` when that ``obs`` is ``C_n`` or an
equivalent publication of ``n`` (a commit descending from ``B_n`` with ``C_n``'s tree), or when ``C_n`` is reachable
from it; for a fence, ``PUBLISHED`` when that ``obs`` is or reaches ``F_k`` (a fence has no equivalent publication,
I9); ``OVERTAKEN`` otherwise. ``late(n)`` holds when an ``OVERTAKEN`` admission's ``C_n`` is newly reached by a later
``obs``: a ``LATE_PUBLICATION`` integrity finding. Fence positions never enter ``late`` or ``reaching`` (D6).

"``E`` becomes ``obs``" (§22.2): :func:`accepts` decides whether a non-null ``obs`` is acceptable as the next
entry's observation: it is ``E``, or an equivalent publication, equal to ``obs``, of the latest pending admission
effect. It is three-valued: yes, a definite no (the graph says ``obs`` does not descend from ``B_n``, or both trees
read and differ; or no equivalence question exists), or cannot say (the graph cannot answer, a tree cannot be read,
or there is no graph reader). ``History``'s fold and the entry-shape rule (:attr:`Publication.violations`) read it
and raise on "cannot say"; classification (``_reaches``) reads "cannot say" as ``UNKNOWN``.

Reachability reads ``History.ancestry``. Without it a publication that is not ``obs`` itself is ``UNKNOWN``.
Reachability of ``C_n`` stands for reachability of an equivalent publication; a deeper equivalent publication is not
searched, so such an admission reads ``OVERTAKEN``, the conservative class (reading F43, C24).
"""

from __future__ import annotations

from functools import cached_property
from typing import Any

PENDING, PUBLISHED, OVERTAKEN, UNKNOWN = "PENDING", "PUBLISHED", "OVERTAKEN", "UNKNOWN"


class Undecidable(LookupError):
    """Whether an ``obs`` is an equivalent publication cannot be decided (the graph cannot answer, a tree cannot be
    read, or no graph reader is composed): derivation raises and concludes nothing, never corruption (R100)."""


def equivalent(history: Any, obs: str, base: str, candidate: str) -> bool | None:
    """Whether ``obs`` is an equivalent publication of ``(B_n, C_n)`` (§22.1): it descends from ``B_n`` and has
    ``C_n``'s tree. ``None`` when that cannot be said: no graph reader, a graph that cannot answer, a tree that
    cannot be read."""

    if history.ancestry is None:
        return None
    descends = history.ancestry(base, obs)
    if descends is None:
        return None
    if not descends:
        return False
    try:
        return history.trees(obs) == history.trees(candidate)
    except Exception:  # an unreadable tree: cannot say (never "not equivalent")
        return None


def decide(history: Any, obs: str, head: str, pending: tuple[str, str] | None) -> bool | None:
    """:func:`accepts` at a prefix whose expected head is ``head`` and latest pending admission effect ``pending``."""

    if obs == head:
        return True
    if pending is None:  # no equivalence question: a definite no, with or without a reader
        return False
    return equivalent(history, obs, *pending)


def accepts(history: Any, obs: str, position: int | None = None) -> bool | None:
    """Whether ``obs`` is acceptable as the observation of the entry after ``position`` (default the history's last
    readable one): ``obs`` is ``E``, or an equivalent publication, equal to ``obs``, of the latest pending admission
    effect (R100, R101's "latest pending"). Yes, no, or ``None`` (cannot say)."""

    head, pending = history.expectation(history.last if position is None else position)
    return decide(history, obs, head, pending)


class Publication:
    """The publication facts of one history."""

    def __init__(self, history: Any, position: int | None = None) -> None:
        """``position`` bounds what is read: a state's view at ``n`` never sees a later entry's observation (gate-lift
        plan R79). None reads the history's last readable position."""

        self.h = history
        last = history.last if position is None else min(position, history.last)
        self.entries = history.chain.entries[: last + 1]

    def _accepted(self, position: int) -> tuple[str, str] | None:
        body = self.entries[position].entry
        admission = body.get("admission") if body["entry_kind"] == "ADMISSION" else None
        if not admission or admission["decision"] != "ACCEPT":
            return None
        return admission["base_commit"], admission["admitted_commit"]

    def _fence(self, position: int) -> tuple[str, str] | None:
        """``(B_n, F_k)`` of a fencing absorption at ``position`` (R104), else None."""

        from .state import admission_effect, publication_effect

        if admission_effect(self.h, position) is not None:
            return None
        return publication_effect(self.h, position)

    def _reaches(self, obs: str, base: str, candidate: str) -> bool | None:
        """Whether ``obs`` reaches ``C_n`` or is an equivalent publication of it; ``None`` when unknowable: no
        graph, a graph that cannot say, or an equivalence that cannot be decided (R100's classification caller)."""

        if obs == candidate:
            return True
        same = self._equivalent(obs, base, candidate)
        if same:
            return True
        if self.h.ancestry is None:
            return None
        reached = self.h.ancestry(candidate, obs)
        if reached:
            return True
        return None if reached is None or same is None else False

    def _lands(self, obs: str, fence_commit: str) -> bool | None:
        """Whether ``obs`` is or reaches ``F_k`` (R104: no fence equivalence); ``None`` when unknowable."""

        if obs == fence_commit:
            return True
        if self.h.ancestry is None:
            return None
        return self.h.ancestry(fence_commit, obs)

    def _equivalent(self, obs: str, base: str, candidate: str) -> bool | None:
        return equivalent(self.h, obs, base, candidate)

    def _next_obs(self, position: int) -> int | None:
        return next((m for m in range(position + 1, len(self.entries)) if self.entries[m].entry.get("obs") is not None),
                    None)

    @cached_property
    def classes(self) -> dict[int, str]:
        """``pub(n)`` of every accepted admission (§22.2), and ``pub(k)`` of every fencing absorption (R104)."""

        out = {}
        for n in range(1, len(self.entries)):
            intent = self._accepted(n)
            fence = self._fence(n) if intent is None else None
            if intent is None and fence is None:
                continue
            m = self._next_obs(n)
            if m is None:
                out[n] = PENDING
                continue
            obs = self.entries[m].entry["obs"]
            reached = self._reaches(obs, *intent) if intent is not None else self._lands(obs, fence[1])
            out[n] = UNKNOWN if reached is None else PUBLISHED if reached else OVERTAKEN
        return out

    @cached_property
    def late(self) -> tuple[int, ...]:
        """``late(n)``: an ``OVERTAKEN`` admission whose ``C_n`` a later ``obs`` newly reaches (§22.2)."""

        return tuple(self.reaching)

    @cached_property
    def reaching(self) -> dict[int, int]:
        """Each late admission ``n`` -> the first later entry whose ``obs`` reaches ``C_n`` (§10.2's reaching
        absorption; gate-lift plan R87)."""

        out: dict[int, int] = {}
        for n, cls in self.classes.items():
            if cls != OVERTAKEN or self._accepted(n) is None:
                continue  # a fence effect raises no LATE_PUBLICATION: its tree is B_n's (D6; R104)
            first = self._next_obs(n)
            for m in range(first + 1, len(self.entries)):
                obs = self.entries[m].entry.get("obs")
                if obs is not None and self._reaches(obs, *self._accepted(n)):
                    out[n] = m
                    break
        return out

    @cached_property
    def violations(self) -> tuple[int, ...]:
        """Entries breaking the entry-shape rule (§22.1): an entry other than an absorption whose non-null ``obs``
        :func:`accepts` definitely refuses at the prefix before it (R100). Derivation treats each as corrupt (§5.7;
        R116). Where ``accepts`` cannot say, this raises :class:`Undecidable`, as the fold does."""

        out = []
        for m in range(1, len(self.entries)):
            body = self.entries[m].entry
            obs = body.get("obs")
            if obs is None or body["entry_kind"] == "ABSORPTION":
                continue
            answer = accepts(self.h, obs, m - 1)
            if answer is None:
                raise Undecidable(f"entry {m}: whether obs {obs} is an equivalent publication cannot be decided")
            if not answer:
                out.append(m)
        return tuple(out)


def publication_at(history: Any, position: int) -> Publication:
    """One ``Publication`` per history and position, shared by every reader of a derivation (its classification
    reads Git ancestry; gate-lift plan L6, same-family check B4)."""

    cache = history.__dict__.setdefault("_publications", {})
    if position not in cache:
        cache[position] = Publication(history, position)
    return cache[position]


__all__ = ["OVERTAKEN", "PENDING", "PUBLISHED", "Publication", "UNKNOWN", "Undecidable", "accepts", "decide", "equivalent",
           "publication_at"]
