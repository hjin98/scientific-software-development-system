"""A18 retained request facts and reader eligibility; no coverage/support dependency.

The admission prefix fixes identity. This module never infers a request from a
coverage deficit and never treats a reading as an independent judgment.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Any

from ssds.ledger.read import CUTOVER_RULESET, TARGET_TYPES
from .frames import frame_state, in_enactment_frame, transformation_of
from .missing_records import retained_json, retained_objects
from .state import UNKNOWN

TAG = 'COVERAGE_INVESTIGATION_REQUEST'


def is_coverage(o: Any) -> bool:
    return o is not None and o.kind == 'INVESTIGATE' and o.params.get('purpose') == 'COVERAGE'


def tenure(s: Any, subject: str) -> Any:
    if s.prospective_tenure(subject):
        return ('enactment', s.frame.enactment)
    start = s.tenure(subject)
    integration = s.h.integrations.get(start)
    if integration is not None and integration.transformation:
        return ('enactment', s.enactment(integration.transformation))
    return ('entry', s.h.chain.entries[start].digest) if start is not None else None


def run(s: Any, subject: str) -> Any:
    return list(s.runs.rid(subject)) if s.mode(subject) == 'NATIVE' \
        and s.view.structure.kind(subject) in ('D1', 'D2') else None


@dataclass(frozen=True)
class Request:
    report: str
    digest: str
    target: dict
    frame: Any
    context: str
    run: Any
    tenure: Any
    domain: str

    @property
    def obligation(self):
        from .workflow import make, INVESTIGATOR
        return make('INVESTIGATE', self.target,
                    {'purpose': 'COVERAGE', 'request': self.report, 'context': self.context, 'run': self.run},
                    holder=INVESTIGATOR)

    def applies(self, s: Any) -> bool:
        subject = self.target['subject']
        if subject not in s.view.structure.units or \
                dict(zip(('subject', 'scope_id', 'rev'), s.subject_triple(subject))) != self.target:
            return False
        if self.frame == 'ADMITTED':
            if s.frame is not None:
                return False
        elif s.frame is not None:
            if s.frame.enactment != self.context:
                return False
        elif self.context not in s.integrated:
            return False
        return tenure(s, subject) == self.tenure and run(s, subject) == self.run


class CoverageRequests:
    def __init__(self, w: Any):
        self.w, self.s = w, w.s

    @cached_property
    def parsed(self) -> dict[str, tuple[Request | None, tuple[str, ...]]]:
        s = self.s
        if s.h.ruleset(s.n)['system'] != CUTOVER_RULESET or s.h.schema(s.n) != 2:
            return {}
        return {rid: self._read(rid) for rid in s.of_kind('FINDING')
                if s.record(rid).get('reason') == ['INSPECTABILITY_GAP']}

    def _read(self, rid: str):
        from .workflow import Workflow
        s, record = self.s, self.s.record(rid)
        if record['frame'] != 'ADMITTED' or record['fields'].get('blocking', False):
            return None, ('request report must be nonblocking and ADMITTED',)
        tagged = []
        for ref in record['refs']:
            value = retained_json(s, ref['digest'])
            if isinstance(value, dict) and value.get('kind') == TAG:
                tagged.append((ref['digest'], value))
        if len(tagged) != 1:
            return None, ('expected exactly one readable tagged request object',)
        digest, value = tagged[0]
        if set(value) != {'kind', 'version', 'target', 'frame', 'run'} \
                or type(value['version']) is not int or value['version'] != 1 \
                or not TARGET_TYPES['triple'](value['target']):
            return None, ('malformed request or unsupported version',)
        position = s.position_of(rid)
        before = Workflow.historical(s.h, position - 1).s
        frame, target = value['frame'], value['target']
        context = 'ADMITTED'
        if frame == 'ADMITTED':
            bound = before
            if record['target'] != {'units': [target['subject']]}:
                return None, ('report does not name the exact admitted subject',)
        elif isinstance(frame, dict) and set(frame) == {'transformation'} \
                and TARGET_TYPES['transformation'](frame):
            x = transformation_of(before, frame['transformation'])
            producers = record['target'].get('records', [])
            if x is None or len(producers) != 1 or producers[0] not in before.records:
                return None, ('missing strictly earlier producing result',)
            producer = before.record(producers[0])
            if producer['kind'] != 'TASK_RESULT' or producer['target'].get('transformation') != x.id:
                return None, ('carrier is not the producing result of the requested frame',)
            context = before.enactment(x.id)
            bound = frame_state(s.h, position - 1, x.id, before)
            if bound is None or context is None:
                return None, ('requested frame does not exist',)
        else:
            return None, ('invalid requested frame',)
        subject = target['subject']
        if subject not in bound.view.structure.units or not bound.view.structure.units[subject].subject \
                or dict(zip(('subject', 'scope_id', 'rev'), bound.subject_triple(subject))) != target \
                or value['run'] != run(bound, subject):
            return None, ('request target/frame/run mismatch',)
        return Request(rid, digest, target, frame, context, value['run'], tenure(bound, subject),
                       bound.view.structure.domain(subject)), ()

    @property
    def requests(self):
        return [r for r, _ in self.parsed.values() if r is not None]

    @property
    def obligations(self):
        from .reports import Reports
        reports = Reports(self.w)
        return [r.obligation for r in self.requests if r.applies(self.s) and self.s.cont(r.report)
                and self.s.status1(r.report) not in ('REVOKED', 'BLOCKED') and not reports.withdrawn(r.report)]

    def request_for(self, o):
        return next((r for r in self.requests if is_coverage(o) and r.obligation.id == o.id), None)

    def reader(self, o, *, actor: str | None, lineage_class: str, lineage: list[str]):
        """Established content authors and authenticated session closures only, never coverage."""
        from ssds.admission.authenticate import lineage_closure, stored_attestations
        s, reasons = self.s, []
        request = self.request_for(o)
        if request is None or not request.applies(s):
            return {'eligible': False, 'authors': [], 'unknown': True, 'reasons': ['request binding unavailable']}
        target = request.target
        probe = {'frame': request.frame, 'target': target}
        authors = self.w.d.j._authors_for(probe, None)(target['subject'], target['rev'])
        bindings = {(s.record(r).get('binding') or {}).get('envelope') for r in s.records}
        attestations = stored_attestations(retained_objects(s), bindings - {None})
        known = set(authors) - {UNKNOWN}
        if lineage_class != 'ATTESTED_FRESH' or not lineage or UNKNOWN in lineage:
            reasons.append('no authenticated closed fresh-session lineage')
        if actor in known or known.intersection(lineage):
            reasons.append('reader overlaps known authors')
        for author in sorted(known):
            if author in attestations:
                closure = lineage_closure(author, attestations[author], attestations)
                if UNKNOWN in closure or set(closure).intersection(lineage):
                    reasons.append('known author lineage is open or overlaps: ' + author)
            elif not any(author in (s.record(r).get('binding') or {}).get('lineage', []) for r in s.records):
                reasons.append('known author has no recorded session proof: ' + author)
        return {'eligible': not reasons, 'authors': sorted(authors), 'unknown': UNKNOWN in authors,
                'reasons': reasons}

    def result_reader(self, o, record):
        binding = record.get('binding') or {}
        return self.reader(o, actor=record['actor'], lineage_class=binding.get('lineage_class'),
                           lineage=binding.get('lineage') or [])
