"""The static classifier (Manual §18.2; Phase G plan §3.3, readings GR20-GR22): advisory, never a record (SD-112).

A versioned, pure function of a tree entry and the evidence its caller passes in. It names the entry's content class
from its mode, fixed magic bytes and a text test over a bounded prefix, never executing, importing or deserializing
anything; it proposes ``QUARANTINE`` for opaque active content, and a kind only from an exact rename's evidence.
"""

from __future__ import annotations

import codecs
import json
import re
from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # annotations only: ``ssds.content`` imports ``analyzers`` while it initializes
    from ssds.content import Entry

#: The version identity: it covers ``BOUND``, the magic table, the extensions and the precedence (GR20).
CLASSIFIER_VERSION = "ssds-classifier/1"
BOUND = 64 * 1024  # one entry's parsing bound, which Manual §25.4 delegates (GR20)



class ContentClass(StrEnum):
    ARCHIVE = "ARCHIVE"
    BINARY = "BINARY"
    EXECUTABLE = "EXECUTABLE"
    GITLINK = "GITLINK"
    LINK = "LINK"
    NATIVE_EXECUTABLE = "NATIVE_EXECUTABLE"
    NOTEBOOK_WITH_OUTPUTS = "NOTEBOOK_WITH_OUTPUTS"
    SERIALIZED = "SERIALIZED"
    TEXT = "TEXT"
    UNKNOWN = "UNKNOWN"


# Manual §18.2's list, read literally (GR21).
OPAQUE = frozenset({
    ContentClass.ARCHIVE.value, ContentClass.BINARY.value, ContentClass.EXECUTABLE.value,
    ContentClass.NATIVE_EXECUTABLE.value, ContentClass.NOTEBOOK_WITH_OUTPUTS.value,
    ContentClass.SERIALIZED.value, ContentClass.UNKNOWN.value,
})
QUARANTINE = "QUARANTINE"
PROPOSAL_DISPOSITIONS = frozenset({QUARANTINE, None})

SERIALIZED_EXTENSIONS = (".pkl", ".pickle", ".joblib")  # text pickle protocols 0-1 escape sniffing
_BZIP2 = re.compile(rb"BZh[1-9]1AY&SY")
_ARCHIVES = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08", b"\x1f\x8b", b"\xfd7zXZ\x00", b"\x28\xb5\x2f\xfd",
             b"7z\xbc\xaf\x27\x1c")
_MACH_O = (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe")


def _magic(head: bytes) -> str | None:
    if head.startswith(_ARCHIVES) or _BZIP2.match(head) or head[257:263] in (b"ustar\0", b"ustar "):  # POSIX, GNU
        return ContentClass.ARCHIVE.value
    if head.startswith(b"\x7fELF") or head.startswith(_MACH_O):
        return ContentClass.NATIVE_EXECUTABLE.value
    if head[:2] == b"MZ" and len(head) >= 64:
        offset = int.from_bytes(head[60:64], "little")
        if head[offset:offset + 4] == b"PE\0\0":
            return ContentClass.NATIVE_EXECUTABLE.value
    if len(head) >= 2 and head[0] == 0x80 and head[1] in (2, 3, 4, 5):
        return ContentClass.SERIALIZED.value
    return None


def _text(data: bytes) -> bool:
    """No NUL in the prefix, and the prefix UTF-8, a multibyte sequence the bound cuts excepted (GR20)."""

    prefix = data[:BOUND]
    if b"\0" in prefix:
        return False
    try:  # an incremental decoder holds back a sequence the bound cut instead of failing on it
        codecs.getincrementaldecoder("utf-8")().decode(prefix, final=len(data) <= BOUND)
        return True
    except UnicodeDecodeError:
        return False


def _notebook(data: bytes) -> str:
    """``NOTEBOOK_WITH_OUTPUTS``, ``TEXT``, or ``UNKNOWN`` when the whole notebook does not fit the bound or does
    not parse; ``json.loads`` builds only data (GR20)."""

    if len(data) > BOUND:
        return ContentClass.UNKNOWN.value
    try:
        document = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError):
        return ContentClass.UNKNOWN.value
    cells = []
    if isinstance(document, dict):
        if isinstance(document.get("cells"), list):  # nbformat 4
            cells += document["cells"]
        sheets = document.get("worksheets") if isinstance(document.get("worksheets"), list) else []
        for sheet in sheets:  # nbformat 3
            if isinstance(sheet, dict) and isinstance(sheet.get("cells"), list):
                cells += sheet["cells"]
    if any(isinstance(c, dict) and c.get("outputs") for c in cells):
        return ContentClass.NOTEBOOK_WITH_OUTPUTS.value
    return ContentClass.TEXT.value


def content_class(path: str, entry: Entry) -> str:
    """One class, by precedence (plan §3.3 3a)."""

    if entry.mode == "120000":
        return ContentClass.LINK.value
    if entry.mode == "160000":
        return ContentClass.GITLINK.value
    data = entry.data
    found = _magic(data[:BOUND])
    if found is not None:
        return found
    if path.endswith(SERIALIZED_EXTENSIONS):
        return ContentClass.SERIALIZED.value
    if not _text(data):
        return ContentClass.BINARY.value
    if path.endswith(".ipynb"):
        notebook = _notebook(data)
        if notebook != ContentClass.TEXT.value:
            return notebook
    return ContentClass.EXECUTABLE.value if entry.mode == "100755" else ContentClass.TEXT.value


@dataclass(frozen=True)
class Proposal:
    """An advisory proposal for one path (Manual §18.2's ``(kind, domain, class)``; plan §3.3 3b): never a record,
    never the unit's kind."""

    path: str
    content_class: str
    disposition: str | None
    kind: str | None
    domain: str | None
    evidence: tuple[str, ...]
    #: the one source, read when each proposal is made, not when the class is defined (gate-lift plan R149)
    version: str = field(default_factory=lambda: CLASSIFIER_VERSION)


def propose(path: str, entry: Entry, renamed_from: tuple[str, str, str, str | None] | None = None) -> Proposal:
    """The proposal for ``path``: ``QUARANTINE`` for an opaque class (GR21); a kind and domain only from an exact
    rename, ``(former path, unit, kind, domain)`` (GR22); else no kind. The extension is evidence, never a kind."""

    cls = content_class(path, entry)
    name = path.rsplit("/", 1)[-1]
    evidence = [f"class {cls}"] + ([f"extension {name[name.rindex('.'):]}"] if "." in name.lstrip(".") else [])
    kind = domain = None
    if renamed_from is not None:
        former, unit, kind, domain = renamed_from
        evidence.append(f"exact rename from {former}, owned by {unit}")
    return Proposal(path, cls, QUARANTINE if cls in OPAQUE else None, kind, domain, tuple(evidence))


__all__ = ["BOUND", "CLASSIFIER_VERSION", "OPAQUE", "PROPOSAL_DISPOSITIONS", "ContentClass",
           "Proposal", "content_class", "propose"]
