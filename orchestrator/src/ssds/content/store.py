"""The blob store and the bounded memos of the in-process tier (Phase G GR56, GR57).

The store is keyed by blob identity and holds bytes, least recently used first out, bounded by the bytes it accounts.
A blob larger than the budget is returned and never stored. No invalidation is needed: a blob identity fixes its
bytes. Every memo here holds values recomputable from a tree, so emptying them (GR57) changes no result.
"""

from __future__ import annotations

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


#: The one process-wide blob store, shared by every reader: a blob identity fixes its bytes in any repository.
STORE = BlobStore()

#: Every memo GR57 empties, registered by the module that owns it.
MEMOS: list[Memo] = []


def memo(bound: int) -> Memo:
    made = Memo(bound)
    MEMOS.append(made)
    return made


def empty() -> None:
    """Empty the blob store and every memo (GR57): each holds only values recomputable from a tree."""

    STORE.clear()
    for item in MEMOS:
        item.clear()
