"""The blob store and the bounded memos of the in-process tier (Phase G GR56, GR57).

The store is keyed by blob identity and holds bytes, least recently used first out, bounded by the bytes it accounts.
A blob larger than the budget is returned and never stored. No invalidation is needed: a blob identity fixes its
bytes. Every memo here holds values recomputable from a tree, so emptying them (GR57) changes no result.

A live tree reader's own caches (13d, GR70) are registered here weakly, so GR57's emptying reaches them too; the
reader deregisters them when it closes.
"""

from __future__ import annotations

import weakref
from collections import OrderedDict
from collections.abc import Callable, Hashable
from typing import Any

#: The budget until the composition root sets GR57's (half the memory ceiling): the content component reads no
#: settings itself.
DEFAULT_BUDGET = 1 << 30


class BlobStore:
    def __init__(self, budget: int | None = None) -> None:
        self._budget = budget
        self._blobs: OrderedDict[str, bytes] = OrderedDict()
        self.accounted = 0

    @property
    def budget(self) -> int:
        return self._budget if self._budget is not None else DEFAULT_BUDGET

    @budget.setter
    def budget(self, value: int | None) -> None:
        self._budget = value
        self._shrink()

    def get(self, oid: str) -> bytes | None:
        data = self._blobs.get(oid)
        if data is not None:
            self._blobs.move_to_end(oid)
        return data

    def put(self, oid: str, data: bytes) -> None:
        size = len(data)
        if size > self.budget or oid in self._blobs:
            return
        self._blobs[oid] = data
        self.accounted += size
        self._shrink()

    def _shrink(self) -> None:
        budget = self.budget
        while self.accounted > budget and self._blobs:
            _, dropped = self._blobs.popitem(last=False)
            self.accounted -= len(dropped)

    def clear(self) -> None:
        self._blobs.clear()
        self.accounted = 0

    def __len__(self) -> int:
        return len(self._blobs)


class Memo:
    """A least-recently-used map bounded by its number of keys."""

    def __init__(self, bound: int) -> None:
        self.bound = bound
        self._items: OrderedDict[Hashable, Any] = OrderedDict()

    def get(self, key: Hashable, compute: Callable[[], Any]) -> Any:
        if key in self._items:
            self._items.move_to_end(key)
            return self._items[key]
        value = compute()
        if self.bound > 0:
            self._items[key] = value
            while len(self._items) > self.bound:
                self._items.popitem(last=False)
        return value

    def clear(self) -> None:
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)


class Bounded:
    """A least-recently-used map bounded by units (13d, GR70): each key is charged the units it is put with, at
    least one, so an empty listing still costs one. A miss returns ``None``. It counts hits, misses, evictions and
    emptyings for the harness and the tests."""

    def __init__(self, bound: int) -> None:
        self.bound = bound
        self._items: OrderedDict[Hashable, tuple[Any, int]] = OrderedDict()
        self.units = 0
        self.hits = self.misses = self.evictions = self.emptied = 0

    def get(self, key: Hashable) -> Any:
        found = self._items.get(key)
        if found is None:
            self.misses += 1
            return None
        self._items.move_to_end(key)
        self.hits += 1
        return found[0]

    def put(self, key: Hashable, value: Any, units: int = 1) -> None:
        units = max(1, units)
        if key in self._items or units > self.bound:
            return
        self._items[key] = (value, units)
        self.units += units
        while self.units > self.bound and self._items:
            _, (_, dropped) = self._items.popitem(last=False)
            self.units -= dropped
            self.evictions += 1

    def __contains__(self, key: object) -> bool:
        return key in self._items

    def discard(self, key: Hashable) -> None:
        found = self._items.pop(key, None)
        if found is not None:
            self.units -= found[1]

    def clear(self) -> None:
        if self._items:
            self.emptied += 1
        self._items.clear()
        self.units = 0

    def __len__(self) -> int:
        return len(self._items)


#: Live readers' caches, held weakly: a reader that is collected without closing leaves nothing registered.
LIVE: weakref.WeakSet[Bounded] = weakref.WeakSet()


def register(cache: Bounded) -> None:
    LIVE.add(cache)


def deregister(cache: Bounded) -> None:
    LIVE.discard(cache)


#: The one process-wide blob store, shared by every reader: a blob identity fixes its bytes in any repository.
STORE = BlobStore()

#: Every memo GR57 empties, registered by the module that owns it.
MEMOS: list[Memo] = []


def memo(bound: int) -> Memo:
    made = Memo(bound)
    MEMOS.append(made)
    return made


def empty() -> None:
    """Empty the blob store, every memo and every live reader's caches (GR57, GR70): each holds only values
    recomputable from a tree."""

    STORE.clear()
    for item in MEMOS:
        item.clear()
    for cache in list(LIVE):
        cache.clear()
