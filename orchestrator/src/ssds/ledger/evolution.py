"""The schema-1 → schema-2 READ transition (7b0 slice 2a §3.1).

Only authenticated readable prefixes enter these selectors. Schema identity and
reader shape are separate from Admission authentication/authorization.
"""
from __future__ import annotations

import json
from typing import Any

from ssds.core.api.v1 import canonical_json
from .schema import (CUTOVER_RULESET, GENERAL_SLOTS, KINDS, MEMORY_SLOTS,
                     _ENVELOPE_REQUIRED, record_id, record_violations)


def read_declarations() -> dict:
    """Closed, complete per-kind field map; not an executable policy language."""
    declarations = []
    for kind, spec in sorted(KINDS.items()):
        paths = [([name], 'schema-discriminator/2' if name == 'schema' else 'unchanged/1')
                 for name in _ENVELOPE_REQUIRED if name != 'fields']
        for field in spec.fields:
            if kind == 'TASK_RESULT' and field == 'slots':
                paths.extend((['fields', 'slots', slot], 'unchanged/1')
                             for slot in sorted(GENERAL_SLOTS | MEMORY_SLOTS))
                paths.append((['fields', 'slots', 'missing_records'], 'missing-records-read/1'))
            else:
                paths.append((['fields', field], 'unchanged/1'))
        declarations.extend({'kind': kind, 'path': path, 'action': 'READ', 'reading': reading}
                            for path, reading in paths)
    return {'from': 1, 'declarations': sorted(declarations, key=canonical_json)}


def migration_problems(record: Any, current: int, system: str) -> list[str]:
    if current != 1 or system != CUTOVER_RULESET:
        return ['SCHEMA_UNSUPPORTED: only schema-1 ssds-rules/4 may activate schema 2']
    fields = record.get('fields') if isinstance(record, dict) else None
    if canonical_json(fields) != canonical_json({'to': 2, 'rules': read_declarations()}):
        return ['SCHEMA_RECORD: the complete closed 1-to-2 READ declaration is required']
    if record.get('schema') != current or record.get('frame') != 'ADMITTED':
        return ['SCHEMA_RECORD: migration uses the old schema and admitted frame']
    return record_violations(record)


def activation(entries: Any, position: int | None = None) -> int | None:
    """The first valid READ declaration's position; its entry still uses schema 1."""
    system = None
    for item in entries if position is None else entries[:position + 1]:
        life = item.lifecycle
        if life is None:
            continue
        if life['kind'] == 'GENESIS':
            system = life['ruleset']['system']
        elif life['kind'] == 'RULESET_ADOPTION':
            system = life['fields']['system']
        elif life['kind'] == 'SCHEMA_MIGRATION' and not migration_problems(life, 1, system):
            return item.position
    return None


def active_schema(entries: Any, position: int | None = None) -> int:
    """Schema in force *after* the named prefix, including the activating entry."""
    if not entries:
        return 1
    return schema_after(entries[-1] if position is None else entries[position])


def schema_after(head: Any) -> int:
    """One authenticated, validated entry's successor reader (also used by trials)."""
    life = head.lifecycle
    return 2 if head.entry['schema'] == 2 or life is not None and life['kind'] == 'SCHEMA_MIGRATION' \
        and canonical_json(life['fields']) == canonical_json({'to': 2, 'rules': read_declarations()}) else 1


def refused_before_activation(entries: Any, identity: str) -> bool:
    m = activation(entries)
    if m is None:
        return False
    return any(r.get('record_id') == identity and 'AUTH_ENVELOPE' in r.get('reasons', ())
               and identity in item.objects
               for item in entries[:m + 1] for r in (item.entry.get('admission') or {}).get('refused', ()))


def historical_reissue(record: dict, entries: Any) -> bool:
    """Mixed-entry reader: match an actually retained pre-activation body.

    Admission independently requires the real base REISSUE listing, never-lost
    kind and original-task authentication; this shape reader cannot grant them.
    """
    if record.get('kind') == 'TASK_RESULT' or record.get('schema') != 1:
        return False
    citation = (record.get('provenance') or {}).get('reissue_of')
    if not isinstance(citation, str) or not refused_before_activation(entries, citation):
        return False
    content = lambda r: {k: v for k, v in r.items() if k not in ('id', 'binding', 'provenance')}
    for item in entries:
        if citation not in item.objects:
            continue
        try:
            body = json.loads(item.objects[citation])
        except (ValueError, TypeError):
            continue
        if isinstance(body, dict) and canonical_json(content(body)) == canonical_json(content(record)) \
                and record.get('provenance') == {**(body.get('provenance') or {}), 'reissue_of': citation}:
            return True
    return False


def entry_record_problems(record: Any, schema: int, entries: Any) -> list[str]:
    errors = record_violations(record, schema=1 if schema == 1 else None)
    if not errors and record['schema'] != schema and not (schema == 2 and historical_reissue(record, entries)):
        errors.append('record schema differs from the in-force reader')
    return errors


def record_version_code(record: Any, schema: int, *, reissue: bool = False) -> str | None:
    value = record.get('schema') if isinstance(record, dict) else None
    # Preserve schema-1's original equality grammar on every legacy path.
    if schema == 1:
        return None if value == 1 else 'SCHEMA_RECORD'
    if schema == 2 and value == 1 and reissue:
        return None  # retained legacy body, not a newly constructed discriminator
    if type(value) is not int:
        return 'SCHEMA_RECORD'
    if value == schema or schema == 2 and value == 1 and reissue:
        return None
    return 'SCHEMA_UNSUPPORTED' if schema == 2 else 'SCHEMA_RECORD'


def shape_violated_beside_version(record: dict, schema: int) -> bool:
    """A record refused for an older, readable version also breaks the closed grammar (SD-291): its identity is wrong,
    or the violation stays when only the version is corrected. An unreadable version has no grammar to judge it by."""

    if record.get('schema') not in range(1, schema) or not record_violations(record):
        return False
    try:
        corrected = {**record, 'schema': schema}
        return record_id(record) != record.get('id') or bool(record_violations({**corrected, 'id': record_id(corrected)}))
    except ValueError:
        return True  # not canonical JSON
