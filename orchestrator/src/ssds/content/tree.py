"""The one content representation: the Git tree entry (Manual §1.5).

A tree maps each tracked path to its entry: the entry mode and the blob bytes,
a gitlink's bytes being the commit identity it records. Nothing is converted:
no end-of-line, encoding, filter or sparse transformation.

An entry also carries its Git blob identity and size (Phase G GR55). An entry
read from Git is lazy: it holds the identity, the size and its reader, and asks
the reader's blob store for the bytes each time, so no tree pins bytes. An
entry built in memory computes its identity when it is made, so every blob
entry has one. A gitlink carries no blob identity: its bytes are the commit it
records, and it compares by them.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterator, Mapping
from typing import Protocol

#: Git entry modes and the entry type each denotes.
MODES = {"100644": "regular", "100755": "executable", "120000": "link", "160000": "gitlink"}
GITLINK = "160000"


def blob_identity(data: bytes) -> str:
    """Git's SHA-1 blob identity of ``data`` (GR41: one object format, SHA-1)."""

    digest = hashlib.sha1(b"blob %d\0" % len(data))  # noqa: S324 - Git's object identity, not a security hash
    digest.update(data)
    return digest.hexdigest()


class BlobSource(Protocol):
    def blob(self, oid: str) -> bytes: ...


class Entry:
    """One tree entry: ``mode`` and ``data`` as always, with ``oid`` (``None`` for a gitlink) and ``size``.

    Equality is on (mode, bytes): two blob entries are equal exactly when their modes and blob identities are
    equal, which reads no bytes; a gitlink compares by the commit it records. Hashing uses the same key."""

    __slots__ = ("mode", "oid", "size", "_data", "_source")

    def __init__(self, mode: str, data: bytes) -> None:
        if mode not in MODES:
            raise ValueError(f"unsupported Git entry mode {mode!r}")
        if not isinstance(data, bytes):
            data = bytes(data)
        _set = object.__setattr__
        _set(self, "mode", mode)
        _set(self, "_data", data)
        _set(self, "_source", None)
        _set(self, "size", len(data))
        _set(self, "oid", None if mode == GITLINK else blob_identity(data))

    @classmethod
    def lazy(cls, mode: str, oid: str, size: int, source: BlobSource) -> Entry:
        """A blob entry read from Git: its bytes come from ``source`` on each access, never kept here."""

        if mode not in MODES or mode == GITLINK:
            raise ValueError(f"unsupported lazy entry mode {mode!r}")
        entry = cls.__new__(cls)
        _set = object.__setattr__
        _set(entry, "mode", mode)
        _set(entry, "oid", oid)
        _set(entry, "size", size)
        _set(entry, "_data", None)
        _set(entry, "_source", source)
        return entry

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("Entry is immutable")

    @property
    def data(self) -> bytes:
        if self._data is not None:
            return self._data
        assert self._source is not None and self.oid is not None
        return self._source.blob(self.oid)

    def _key(self) -> tuple[str, str | bytes]:
        if self.mode == GITLINK:
            return (self.mode, self.data)
        return (self.mode, self.oid)  # type: ignore[return-value]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entry):
            return NotImplemented
        return self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def __repr__(self) -> str:
        return f"Entry(mode={self.mode!r}, oid={self.oid!r}, size={self.size})"

    @property
    def type(self) -> str:
        return MODES[self.mode]

    @property
    def is_text_file(self) -> bool:
        """Span terms resolve only in regular and executable files (§1.5)."""

        return self.mode in ("100644", "100755")


class Tree(Mapping[str, Entry]):
    """An immutable path -> entry map.

    Two trees are equal exactly when their (path, mode, blob identity) listings are equal (GR55). Equal tree
    identities, when both trees were read from Git, are a shortcut to "equal"; unequal identities decide nothing,
    since an empty subtree or a mode Git canonicalizes changes the identity but not the listing."""

    def __init__(self, entries: Mapping[str, Entry | bytes], identity: str | None = None) -> None:
        normalized: dict[str, Entry] = {}
        for path, value in entries.items():
            check_path(path)
            normalized[path] = value if isinstance(value, Entry) else Entry("100644", value)
        self._entries = dict(sorted(normalized.items(), key=lambda item: item[0].encode("utf-8")))
        self.identity = identity

    @classmethod
    def _validated(cls, records: tuple[tuple[str, Entry], ...], identity: str | None = None) -> Tree:
        """A tree from records already validated and strictly increasing as UTF-8 bytes (13d's shared listing,
        GR68): each path passed ``check_path`` and each value is an ``Entry``, so nothing is checked or sorted
        again."""

        made = cls.__new__(cls)
        made._entries = dict(records)
        made.identity = identity
        return made

    def __getitem__(self, path: str) -> Entry:
        return self._entries[path]

    def __iter__(self) -> Iterator[str]:
        return iter(self._entries)

    def __len__(self) -> int:
        return len(self._entries)

    def __contains__(self, path: object) -> bool:
        return path in self._entries

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Mapping):
            return NotImplemented
        if isinstance(other, Tree):
            if self.identity is not None and self.identity == other.identity:
                return True
            return self._entries == other._entries
        return dict(self.items()) == dict(other.items())

    __hash__ = None  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"Tree({len(self._entries)} entries)"

    def replace(self, changes: Mapping[str, Entry | bytes | None]) -> Tree:
        """A new tree with ``changes`` applied; ``None`` removes a path."""

        merged: dict[str, Entry | bytes] = dict(self._entries)
        for path, value in changes.items():
            if value is None:
                merged.pop(path, None)
            else:
                merged[path] = value
        return Tree(merged)


class UnrepresentablePath(ValueError):
    """A path the content model cannot represent: not UTF-8, or not one :func:`check_path` admits."""


def check_path(path: str) -> None:
    """A validated repository-relative path: no absolute, empty, dot or backslash segments."""

    if not path or path.startswith("/") or "\\" in path or "\0" in path:
        raise UnrepresentablePath(f"not a repository-relative path: {path!r}")
    if any(part in ("", ".", "..") for part in path.split("/")):
        raise UnrepresentablePath(f"not a repository-relative path: {path!r}")


def decoded_path(raw: bytes) -> str:
    """The name of a listed file, link or submodule as text, which it is only in UTF-8."""

    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise UnrepresentablePath(f"not a path in UTF-8: {raw!r}") from None
