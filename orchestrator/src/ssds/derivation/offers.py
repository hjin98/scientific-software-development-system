"""Offered content and required review items (Manual §§18.1, 16.5, amendment A11)."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Set
from dataclasses import dataclass

from ssds.content import Tree


def blobs_given(base: Tree, candidate: Tree) -> dict[str, bytes]:
    """The blobs a change gives to paths, using raw Git blob bytes and ignoring file modes."""

    changes = {}
    for path, entry in candidate.items():
        if entry.type == "gitlink":
            continue  # a gitlink names a commit, not a blob
        prior = base.get(path)
        if prior is None or prior.type == "gitlink" or prior.data != entry.data:
            changes[path] = entry.data
    return changes


@dataclass(frozen=True)
class SharedOfferContent:
    matching: Mapping[str, frozenset[str]]
    required_paths: frozenset[str]
    own_authors: Mapping[str, frozenset[str]]


def shared_offer_content(candidate_change: Mapping[str, bytes], offers: Mapping[str, Mapping[str, bytes]], *,
                         named: Set[str] = frozenset(), cleared: Set[str] = frozenset(),
                         obligation: str | None = None,
                         collected_from: Mapping[str, tuple[str, str]] | None = None) -> SharedOfferContent:
    """Read matches, required review paths and authors among admitted offered changes.

    ``cleared`` names applicable offers with an independent standing ABSORB and no standing adverse
    disposition. ``collected_from`` maps an offer to its verified producing obligation and actor.
    Without that verified provenance, an unnamed offer follows the unknown-authorship review rule.
    """

    matching: dict[str, set[str]] = defaultdict(set)
    own_authors: dict[str, set[str]] = defaultdict(set)
    required, covered = set(), set()
    collected_from = collected_from or {}
    for offer, change in offers.items():
        for path, blob in change.items():
            if candidate_change.get(path) != blob:
                continue
            matching[path].add(offer)
            if offer in cleared:
                covered.add(path)
            if offer in named:
                continue
            producer = collected_from.get(offer)
            if producer is not None and producer[0] == obligation:
                own_authors[path].add(producer[1])
            else:
                required.add(path)

    return SharedOfferContent(
        {path: frozenset(ids) for path, ids in sorted(matching.items())},
        frozenset(required - covered),
        {path: frozenset(actors) for path, actors in sorted(own_authors.items())},
    )


def human_offer_base(history, position: int, offered: str) -> str | None:
    """Latest admitted head known to be an ancestor of the immutable offered commit.

    An undecidable newer comparison withholds the result. A match at an older
    position cannot determine the base while the newer one remains possible.
    """

    compared = set()
    for index in range(position, -1, -1):
        head = history.head(index)
        if head == offered:
            return head
        if head in compared:
            continue
        compared.add(head)
        reaches = None if history.ancestry is None else history.ancestry(head, offered)
        if reaches is None:
            return None
        if reaches:
            return head
    return None
