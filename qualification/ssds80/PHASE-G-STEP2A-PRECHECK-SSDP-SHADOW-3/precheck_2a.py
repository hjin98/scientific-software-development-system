"""Phase G step 2a/GR15 read-only pre-check (plan revision 12, §3.1 2a; authorized 2026-11-03).

Reads one ledger through the SSDS read API and reports, without writing anything:
- every `paths` value (a `paths` target, an INTAKE_DISPOSITION `paths` field) and whether it meets 2a's draft grammar;
- every `execution`-mode basis entry on an INTAKE_* record (GR15 would refuse it);
- whether the current closed schema already refuses any record (sanity);
- counts by entry kind and record kind (ABSORPTION entries are GR14's foreign changes).
The ledger repository's files (path, size, mtime) are fingerprinted before and after; they must be equal.

Usage: python -I -B precheck_2a.py <orchestrator/src> <ledger_id> [--self-test]
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import unicodedata
from collections import Counter
from pathlib import Path

MAX_PATH_BYTES = 4096  # §3.1 2a's value for the limit §25.4 delegates


def path_problems(value: object) -> list[str]:
    """2a's draft grammar: why ``value`` is not a valid repository-relative path (empty when it is)."""
    if not isinstance(value, str) or not value:
        return ["not a non-empty string"]
    out = []
    try:
        encoded = value.encode("utf-8")
    except UnicodeEncodeError:
        return ["not valid UTF-8"]
    if len(encoded) > MAX_PATH_BYTES:
        out.append("over 4096 bytes")
    if value.startswith("/"):
        out.append("absolute")
    if value.endswith("/"):
        out.append("trailing /")
    if "\\" in value:
        out.append("backslash")
    if any(unicodedata.category(c) == "Cc" for c in value):
        out.append("control character")
    parts = value.split("/")
    if any(p == "" for p in parts[1:-1]) or "//" in value:
        out.append("empty component")
    if any(p in (".", "..") for p in parts):
        out.append("dot component")
    return out


def record_paths(record: dict) -> list[str]:
    found = []
    target = record.get("target")
    if isinstance(target, dict) and set(target) == {"paths"} and isinstance(target["paths"], list):
        found += target["paths"]
    fields = record.get("fields")
    if record.get("kind") == "INTAKE_DISPOSITION" and isinstance(fields, dict) and isinstance(fields.get("paths"), list):
        found += fields["paths"]
    return found


def intake_execution_bases(record: dict) -> int:
    if not str(record.get("kind", "")).startswith("INTAKE_"):
        return 0
    return sum(1 for b in record.get("basis") or [] if isinstance(b, dict) and b.get("mode") == "execution")


def fingerprint(root: Path) -> str:
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath, name)
            st = p.lstat()
            h.update(f"{p.relative_to(root)}\0{st.st_size}\0{st.st_mtime_ns}\n".encode())
    return h.hexdigest()


def self_test() -> None:
    good = ["guide.md", "a/b c/ü.txt", "orchestrator/src/ssds", "x" * 4096]
    bad = {"": "not a non-empty string", "/abs": "absolute", "a/../b": "dot component", "./a": "dot component",
           "a//b": "empty component", "a/": "trailing /", "a\\b": "backslash", "a\x00b": "control character",
           "a\nb": "control character", "a\x7fb": "control character", "y" * 4097: "over 4096 bytes"}
    for g in good:
        assert path_problems(g) == [], (g, path_problems(g))
    for b, why in bad.items():
        assert why in path_problems(b), (b, path_problems(b))
    rec = {"kind": "INTAKE_DISPOSITION", "target": {"digest": "sha256:" + "0" * 64}, "fields": {"paths": ["/x"]},
           "basis": [{"mode": "execution", "target": {}, "class": "EXACT"}]}
    assert record_paths(rec) == ["/x"] and intake_execution_bases(rec) == 1
    rec2 = {"kind": "INTAKE_CLASSIFICATION", "target": {"paths": ["a", "b/c"]}, "basis": []}
    assert record_paths(rec2) == ["a", "b/c"] and intake_execution_bases(rec2) == 0
    rec3 = {"kind": "REALIZATION", "target": {"spec": {}}, "basis": [{"mode": "execution"}]}
    assert record_paths(rec3) == [] and intake_execution_bases(rec3) == 0
    print("self-test: PASS")


def main() -> int:
    src, ledger_id = Path(sys.argv[1]).resolve(), sys.argv[2]
    if "--self-test" in sys.argv:
        self_test()
        return 0
    sys.path.insert(0, str(src))
    from ssds.core.api.v1 import ssds_home
    from ssds.ledger.qualification import Home
    from ssds.ledger.read import index_records, read_chain, record_violations

    home = Home(ssds_home())
    home.check(ledger_id)  # the Phase D threat boundary, read-only
    repo = home.ledger_repository(ledger_id)
    before = fingerprint(repo)
    chain = read_chain(repo, ledger_id)
    index = index_records(chain)
    after = fingerprint(repo)

    entry_kinds = Counter(e.entry.get("entry_kind") for e in chain.entries)
    record_kinds = Counter(r.get("kind") for r in index.records.values())
    paths_seen, path_bad, exec_bases, schema_bad = 0, [], 0, []
    for rid, record in index.records.items():
        for p in record_paths(record):
            paths_seen += 1
            if path_problems(p):
                path_bad.append({"record": rid, "problems": path_problems(p)})
        exec_bases += intake_execution_bases(record)
        if record_violations(record):
            schema_bad.append({"record": rid, "violations": record_violations(record)})
    report = {
        "ledger": ledger_id, "home": str(home.root), "entries": len(chain.entries),
        "readable_through": chain.readable_through, "entry_kinds": dict(entry_kinds),
        "record_kinds": dict(record_kinds), "paths_values": paths_seen, "paths_violations": path_bad,
        "intake_execution_basis_entries": exec_bases, "current_schema_violations": schema_bad,
        "repository_unchanged": before == after,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if before == after else 2


if __name__ == "__main__":
    sys.exit(main())
