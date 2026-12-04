"""L9h's bounded scratch-only /4 adoption and pre-signing impact showing.

Only missing-record stakeholder membership may change. This is not the general
ruleset-evolution API: no command or production composition enables it.
"""
from __future__ import annotations

import hashlib
import tomllib
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from ssds.derivation import (KNOWN_ANALYZER_SETS, History, Policy, State, Support, Workflow,
                             frame_at, gate_exclusions, missing_record_source, transformation_of)
from ssds.ledger.read import CUTOVER_RULESET, active_schema, record_violations, with_id

from .checks import MAX_OBJECT_BYTES, over_bounds, oversize, secret_detected, too_deep
from .genesis import policy_object_hit
from .request import EntryInvalid

KEY = 'missing_record_stakeholders'


class AdoptionInvalid(EntryInvalid):
    """A pre-effect boundary failure, with only objects that are safe to retain."""

    def __init__(self, code: str, detail: str, objects: Mapping[str, bytes] | None = None):
        super().__init__(f'{code}: {detail}')
        self.code, self.detail, self.objects = code, detail, dict(objects or {})


class LifecycleRefused(EntryInvalid):
    """A held rejected ADMISSION receipt; detail is reconstructed from its retained objects."""

    def __init__(self, position: int, receipt: str, submitted: str, code: str):
        super().__init__(f'{code}: adoption {submitted} refused at {position} ({receipt})')
        self.position, self.receipt, self.submitted, self.code = position, receipt, submitted, code


def digest(data: bytes) -> str:
    return 'sha256:' + hashlib.sha256(data).hexdigest()


def record_guard(record: Mapping[str, Any]) -> None:
    if over_bounds(record) or oversize(record):
        raise AdoptionInvalid('SCHEMA_BOUND', 'adoption record exceeds input bounds')
    if secret_detected(record):
        raise AdoptionInvalid('SECRET_DETECTED', 'adoption record contains prohibited content')


def _policy_bytes(data: bytes, identity: str) -> dict:
    """Scan before retention, including raw malformed TOML. No unsafe bytes escape in an exception."""
    if len(data) > MAX_OBJECT_BYTES:
        raise AdoptionInvalid('SCHEMA_BOUND', 'selected policy exceeds object bound')
    try:
        raw = tomllib.loads(data.decode('utf-8'))
    except (ValueError, RecursionError) as exc:
        if secret_detected(data.decode('utf-8', 'replace')):
            raise AdoptionInvalid('SECRET_DETECTED', 'selected raw policy contains prohibited content') from None
        if isinstance(exc, RecursionError):
            raise AdoptionInvalid('SCHEMA_BOUND', 'selected policy exceeds depth bound') from None
        # Undecodable bytes and escaped malformed input cannot be certified for retention.
        safe = {} if isinstance(exc, UnicodeDecodeError) or b'\\' in data else {identity: data}
        raise AdoptionInvalid('SCHEMA_POLICY', f'policy TOML/UTF-8: {exc}', safe) from None
    if too_deep(raw):
        raise AdoptionInvalid('SCHEMA_BOUND', 'selected policy exceeds depth bound')
    if policy_object_hit(data):
        raise AdoptionInvalid('SECRET_DETECTED', 'selected policy contains prohibited content')
    return raw


def _known_analyzers(pinned):
    if isinstance(pinned, str):
        return KNOWN_ANALYZER_SETS.get(pinned)
    return next((s for s in KNOWN_ANALYZER_SETS.values()
                 if s == frozenset(pinned) and len(pinned) == len(s)), None)


def _remainder(raw: dict, stakeholder_domains: set[str]) -> dict:
    # Tables created solely to designate stakeholders are equivalent to absent tables.
    out = {k: v for k, v in raw.items() if k != 'domains'}
    domains = {d: {k: v for k, v in table.items() if k != KEY} for d, table in raw.get('domains', {}).items()}
    domains = {d: table for d, table in domains.items() if table or d not in stakeholder_domains}
    if domains:
        out['domains'] = domains
    return out


def selected_policy(history: History, record: Mapping[str, Any], objects: Mapping[str, bytes] | None = None
                    ) -> tuple[Policy, dict[str, bytes]]:
    """Validate the supported operation and reconstruct target bytes before applying its pinned grammar."""
    record_guard(record)
    if record_violations(record) or record.get('kind') != 'RULESET_ADOPTION' or record.get('frame') != 'ADMITTED':
        raise AdoptionInvalid('SCHEMA_RECORD', 'expected an admitted-frame RULESET_ADOPTION')
    at = history.last
    old, fields = history.ruleset(at), record['fields']
    if history.schema(at) != 2 or old['system'] != CUTOVER_RULESET or fields['system'] != old['system']:
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'only activated schema-2 same-system /4 adoption is supported')
    if record['schema'] != 2:
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'adoption record must use active schema 2')
    known = _known_analyzers(old['analyzers'])
    proposed = fields['analyzers']
    if known is None or len(proposed) != len(set(proposed)) or frozenset(proposed) != known \
            or fields.get('doctrine') != old.get('doctrine'):
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'analyzers and doctrine must retain their known prior identities')
    identity = fields['policy']
    supplied = objects or {}
    if set(supplied) - {identity}:
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'only the selected policy object may be supplied')
    data = supplied.get(identity, history.objects.get(identity))
    if not isinstance(data, bytes) or digest(data) != identity:
        raise AdoptionInvalid('REF_OBJECT', 'selected policy bytes are missing or do not match their digest')
    raw = _policy_bytes(data, identity)
    kept = {identity: data}
    try:
        if type(raw.get('schema')) is not int or raw['schema'] != 1:
            raise ValueError('policy.schema must be integer 1')
        proposed_policy = Policy.parse(data, system=fields['system'])
    except ValueError as exc:
        raise AdoptionInvalid('SCHEMA_POLICY', str(exc), kept) from None
    previous = history.objects.get(old['policy'])
    if previous is None:
        raise AdoptionInvalid('REF_OBJECT', 'previous policy bytes are unavailable', kept)
    try:
        prior = tomllib.loads(previous.decode('utf-8'))
        if type(prior.get('schema')) is not int or prior['schema'] != 1:
            raise ValueError('previous policy.schema must be integer 1')
        Policy.parse(previous, system=old['system'])
    except (ValueError, KeyError) as exc:
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', f'previous policy is not supported: {exc}', kept) from None
    stakeholder_domains = {d for doc in (raw, prior) for d, table in doc.get('domains', {}).items() if KEY in table}
    if _remainder(raw, stakeholder_domains) != _remainder(prior, stakeholder_domains):
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'only domain missing-record stakeholder membership may change', kept)
    return proposed_policy, kept


def lifecycle_entry(admission, chain, record, obs) -> dict:
    head = chain.entries[chain.readable_through]
    return {'ledger_id': admission.ledger_id, 'position': head.position + 1, 'schema': active_schema(chain.entries),
            'prev': head.digest, 'entry_kind': 'LIFECYCLE', 'host_key_id': admission.key.key_id,
            'incarnation_id': admission.incarnation_id, 'obs': obs, 'admission': None, 'absorption': None,
            'lifecycle': record, 'records': []}


def _contexts(s):
    yield 'ADMITTED', s
    for xid in sorted(s.submissions):
        x = transformation_of(s, xid)
        if x is not None:
            frame = frame_at(s.h, s.n, x, s.enactment(xid))
            if frame.exists:
                yield xid, State(s.h, s.n, frame)


def _projection(s, affected_domains):
    w = Workflow(Support(s))
    subjects = sorted(u for u, unit in s.view.structure.units.items() if unit.subject)
    gaps = []
    for subject in (u for u in subjects if s.view.structure.domain(u) in affected_domains):
        target = dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple(subject)))
        source = missing_record_source(w, target)
        gaps.append({'target': target, 'roots': source['roots'], 'dispositions': source['dispositions'],
                     'exclusions': gate_exclusions(w, target)})
    return {'gaps': gaps, 'obligations': [{'id': o.id, 'kind': o.kind, 'target': o.target,
                                         'discharge': w.discharge(o)} for o in w.obligations],
            'revisions': {u: list(s.subject_triple(u)) for u in subjects},
            'structural_defects': [asdict(d) for d in s.s0.defects],
            'quarantine': [list(k) for k in sorted(s.s0.quarantine)]}


def impact(admission, chain, record, objects, obs) -> dict:
    """A complete deterministic showing at this head, from the actual before/trial semantic owners."""
    h = History(chain, admission.trees, ancestry=admission.ancestry, parents=admission.parents)
    proposed, _ = selected_policy(h, record, objects)
    before = State(h)
    current = before.policy
    domains = sorted(set(current.domains) | set(proposed.domains))
    changed = [{'domain': d, 'before': list(current.get(d, KEY)), 'after': list(proposed.get(d, KEY))}
               for d in domains if set(current.get(d, KEY)) != set(proposed.get(d, KEY))]
    affected_domains = {row['domain'] for row in changed}
    trial = admission.trial(chain, lifecycle_entry(admission, chain, record, obs), objects)
    old_contexts = dict(_contexts(before))
    new_contexts = dict(_contexts(trial.s))
    if old_contexts.keys() != new_contexts.keys():
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'impact reconstruction changed the available frames')
    contexts = []
    for name in old_contexts:
        old, new = old_contexts[name], new_contexts[name]
        a, b = _projection(old, affected_domains), _projection(new, affected_domains)
        if old.view.structure.decl != new.view.structure.decl or any(
                a[k] != b[k] for k in ('revisions', 'structural_defects', 'quarantine')):
            raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'adoption changed structure, revisions, legality or quarantine')
        contexts.append({'frame': name, 'before': a, 'after': b,
                         'reopening': [o for o in b['obligations'] if o['discharge'] == 'OPEN'
                                       and any(p['id'] == o['id'] and p['discharge'] != 'OPEN'
                                               for p in a['obligations'])]})
    old_rules = h.ruleset(h.last)
    return {'ledger_id': admission.ledger_id, 'position': h.last, 'head': chain.entries[h.last].digest,
            'record': record['id'], 'prior_policy': old_rules['policy'], 'proposed_policy': record['fields']['policy'],
            'memberships': changed, 'contexts': contexts,
            'invariants': {'system': old_rules['system'], 'analyzers': sorted(before.analyzer_set),
                           'doctrine': old_rules.get('doctrine'), 'vocabulary': 'unchanged registries',
                           'strata': 'unchanged registries and policy remainder', 'product': h.head(h.last)}}


@dataclass(frozen=True)
class PreparedAdoption:
    record: dict
    showing: dict
    objects: dict[str, bytes]


def prepare_adoption(admission, actor: str, policy: bytes) -> PreparedAdoption:
    """Prepare an unsigned adoption from explicit retained-content bytes; read no mutable policy path."""
    admission._entry({'records': [{'kind': 'RULESET_ADOPTION'}]})
    if 'RULESET_ADOPTION' not in admission.lifecycle_kinds:
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'adoption is not opted into this scratch composition')
    chain = admission.held_head()
    h = History(chain, admission.trees, ancestry=admission.ancestry, parents=admission.parents)
    old = h.ruleset(h.last)
    known = _known_analyzers(old['analyzers'])
    if known is None:
        raise AdoptionInvalid('SCHEMA_UNSUPPORTED', 'previous analyzer set is unknown')
    fields = {**old, 'policy': digest(policy), 'analyzers': sorted(known)}
    # A later re-enrollment is a fresh signed intent, not the earlier lifecycle record.
    record = with_id({'schema': active_schema(chain.entries), 'kind': 'RULESET_ADOPTION', 'target': None,
                      'outcome': None, 'actor': actor, 'actor_class': 'HUMAN', 'binding': None,
                      'basis': [], 'supersedes': [], 'reason': [], 'frame': 'ADMITTED', 'fields': fields,
                      'refs': [], 'provenance': None,
                      'ruleset': {**{k: old[k] for k in ('system', 'policy')},
                                  'analyzers': next(d for d, s in KNOWN_ANALYZER_SETS.items() if s == known)},
                      'governs': chain.genesis['governs'],
                      'recorded_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')})
    objects = {fields['policy']: policy}
    obs = admission._expected(chain.entries)
    return PreparedAdoption(record, impact(admission, chain, record, objects, obs), objects)
