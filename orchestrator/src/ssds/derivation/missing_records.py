"""A14 missing-record source: S3 only, reading retained S0/S1/S2 facts.

Typed content is inert. No filesystem discovery, external I/O, scientific
classification, new policy evaluator or S2 dependency lives here.
"""
from __future__ import annotations

import json
from typing import Any

from ssds.core.api.v1 import canonical_json
from ssds.ledger.schema import (TRIPLE, gap_ref, missing_inventory, missing_resolution,
                                shape, is_int, one_of, _unique_typed)


def inventory(record: dict) -> dict | None:
    value = (record.get('fields', {}).get('slots') or {}).get('missing_records')
    return value if record.get('schema') == 2 and missing_inventory(value) else None


def retained_json(state: Any, digest: str) -> Any:
    data = state.h.objects.get(digest)
    try:
        return json.loads(data) if data is not None else None
    except (ValueError, TypeError, UnicodeError):
        return None


def question_content(state: Any, question: dict) -> dict | None:
    if question['kind'] != 'HUMAN_QUESTION':
        return None
    found = []
    for ref in question['refs']:
        value = retained_json(state, ref['digest'])
        if isinstance(value, dict) and value.get('kind') == 'MISSING_RECORD_QUESTION':
            found.append(value)
    if len(found) != 1:
        return None
    value = found[0]
    check = shape({'kind': one_of('MISSING_RECORD_QUESTION'), 'version': lambda v: type(v) is int and v == 1,
                   'target': TRIPLE, 'gaps': lambda v: _unique_typed(v, gap_ref, nonempty=True)})
    return value if check(value) else None


def human_content(w: Any, answer: dict) -> tuple[dict, dict] | None:
    """Join only through the real question's HUMAN_ATTENTION identity, never prose."""
    if answer['kind'] != 'HUMAN_DECISION' or answer['outcome'] != 'ANSWER':
        return None
    ref = answer['fields'].get('content_ref') or {}
    value = retained_json(w.s, ref.get('digest'))
    check = shape({'kind': one_of('MISSING_RECORD_DISPOSITION'), 'version': lambda v: type(v) is int and v == 1,
                   'target': TRIPLE, 'resolutions': lambda v: _unique_typed(v, missing_resolution, nonempty=True)})
    if not check(value) or len({r['id'] for r in value['resolutions']}) != len(value['resolutions']):
        return None
    # An answered attention can leave the live obligation set. Recover its real
    # identity at the answer's admission base, with the existing Workflow owner.
    from .workflow import Workflow
    at = w.s.position_of(answer['id'])
    before = Workflow.historical(w.s.h, at - 1)
    o = next((o for o in before.of_kind('HUMAN_ATTENTION')
              if o.id == answer['target']['obligation']), None)
    question = w.s.records.get(o.target.get('report')) if o is not None else None
    if question is None:
        return None
    # State.records stores RecordFacts; use the public accessor.
    q = w.s.record(o.target['report'])
    content = question_content(w.s, q)
    if content is None or content['target'] != value['target'] \
            or any(r['target'] != content['target'] or r['gap'] not in content['gaps']
                   for r in value['resolutions']):
        return None
    return q, value


def reference_codes(w: Any, record: dict) -> set[str]:
    """Held-prefix checks for a new typed result. Co-submission cannot establish an earlier reference."""
    value = inventory(record)
    if value is None:
        return set()
    s = w.s
    errors = set()
    tasks = {(s.record(r).get('binding') or {}).get('task') for r in s.records}
    obligations = None

    def source(ref):
        nonlocal obligations
        if 'record' in ref and ref['record'] not in s.records:
            errors.add('REF_RECORD')
        if 'task' in ref and ref['task'] not in tasks:
            errors.add('REF_EXECUTION')
        if 'obligation' in ref:
            if obligations is None:
                from .workflow import Workflow
                obligations = {o.id for n in range(s.n + 1) for o in
                               Workflow.historical(s.h, n).binding_index().values()}
            if ref['obligation'] not in obligations:
                errors.add('REF_OBLIGATION')

    for ref in value['coverage']['examined']:
        source(ref)
    for gap in value['entries']:
        missing = gap['missing']
        source({'record': missing['record']} if 'record' in missing else missing['expected']['anchor'])
        if gap['continuation'] is not None and gap['continuation'] not in s.records:
            errors.add('REF_RECORD')
    for resolution in value['resolutions']:
        root = resolution['gap']
        original = inventory(s.record(root['result'])) if root['result'] in s.records else None
        root_exists = original is not None and any(g['id'] == root['entry'] for g in original['entries'])
        if not root_exists:
            errors.add('REF_RECORD')
        if set(resolution['evidence']) - s.records.keys():
            errors.add('REF_RECORD')
        for ref in resolution['replaces']:
            rid = ref.get('result', ref.get('answer'))
            if rid not in s.records:
                errors.add('REF_RECORD')
                continue
            prior = inventory(s.record(rid)) if 'result' in ref else None
            joined = human_content(w, s.record(rid)) if 'answer' in ref else None
            prior = prior if prior is not None else joined[1] if joined else None
            old = next((r for r in prior['resolutions'] if r['id'] == ref['resolution']), None) if prior else None
            if old is None:
                errors.add('REF_RECORD')
            elif root_exists and (old['gap'] != root or old['target'] != resolution['target']):
                errors.add('REF_TARGET')
    return errors
