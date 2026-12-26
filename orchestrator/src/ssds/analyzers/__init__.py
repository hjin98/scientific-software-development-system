"""Analyzers (Manual §26.1): derived relations, interface extraction, diff-to-unit
mapping and completeness declarations (§14.5). Never claims completeness it does
not have.

The analyzer set is pinned by the ruleset (Manual §5.9); a host's installation
never supplies one.
"""

from . import classify, pem, python
from .python import (
    Definition,
    ImportFacts,
    TestFacts,
    UnitFacts,
    declared_requirements,
    imports,
    is_requirements_file,
    is_test_file,
    module_names,
    parses,
    public_interface,
    requirement_name,
    stubs,
    test_facts,
    unit_comments,
    unit_facts,
)
from .reading import total
from .units import dimension

#: Analyzer identity per file extension in the system ruleset's analyzer set.
ANALYZER_SET = {".py": python.ANALYZER_ID}
#: The system's readers of repository content that no file extension selects: the PEM reader (Manual §16.11 (a),
#: "an analyzer in the sense of §5.9"). A host holds them with the extension analyzers (C3, SD-149).
SYSTEM_READERS = (pem.ANALYZER_ID,)
#: The analyzer sets a system version has pinned at genesis, in the order genesis lists them: before gate-lift L2a,
#: the Python analyzer alone; since (C3 (a), SD-149), the PEM reader too.
SYSTEM_SETS = ((python.ANALYZER_ID,), (python.ANALYZER_ID, pem.ANALYZER_ID))


def analyzer_for(path: str) -> str | None:
    """The pinned analyzer identity for a file, or None when no analyzer covers its language."""

    for extension, identity in ANALYZER_SET.items():
        if path.endswith(extension):
            return identity
    return None


def resolve_symbol(path: str, data: bytes, symbol: str) -> tuple[int, int] | None:
    if analyzer_for(path) == python.ANALYZER_ID:
        return python.resolve_symbol(path, data, symbol)
    return None


def symbol_matches(path: str, data: bytes, symbol: str) -> tuple[Definition, ...] | None:
    if analyzer_for(path) == python.ANALYZER_ID:
        return python.symbol_matches(path, data, symbol)
    return None


__all__ = [
    "ANALYZER_SET", "SYSTEM_READERS", "SYSTEM_SETS", "classify", "pem", "Definition", "ImportFacts", "TestFacts", "analyzer_for", "declared_requirements", "imports",
    "is_requirements_file", "is_test_file", "module_names", "parses", "public_interface", "python", "requirement_name", "resolve_symbol",
    "stubs", "test_facts", "total", "UnitFacts", "dimension", "unit_comments", "unit_facts",
]
