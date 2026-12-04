"""A18 retained request facts and reader eligibility; no coverage/support dependency.

The admission prefix fixes identity. This module never infers a request from a
coverage deficit and never treats a reading as an independent judgment.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Any

from ssds.ledger.read import CUTOVER_RULESET, TARGET_TYPES
from ssds.ledger.schema import _frame_ok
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
        if record['schema'] != 2 or s.h.ruleset(s.position_of(rid))['system'] != CUTOVER_RULESET:
            return None, ('request was admitted outside the A18 schema/system boundary',)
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
        elif _frame_ok(frame):
            x = transformation_of(before, frame['transformation'])
            producers = record['target'].get('records', [])
            if x is None or len(producers) != 1 or producers[0] not in before.records:
                return None, ('missing strictly earlier producing result',)
            producer = before.record(producers[0])
            context = before.enactment(x.id)
            if producer['kind'] != 'TASK_RESULT' or producer['target'].get('task') != context \
                    or before.enactment(producer['target'].get('transformation')) != context:
                return None, ('carrier is not the producing result of the requested frame',)
            if set(frame) != {'transformation'} and not any(before.record(r)['frame'] == frame for r in before.records):
                return None, ('rebase descriptor is not its admitted producing frame',)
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
        if UNKNOWN in authors:
            # Unknown portions can retain any earlier recorded content. Include
            # this subject's candidate producers (also across a clean rebase)
            # and all admitted revisions, including the merged head. Fully
            # recorded replacement content keeps its exact-revision authors.
            subject = target['subject']
            for (unit, _), makers in self.w.d.j._candidate_pieces(probe).items():
                if unit == subject:
                    authors |= makers
            revisions = {s.h.view(k).rev(subject) for k in range(s.n + 1)
                         if subject in s.h.view(k).structure.units}
            for rev in revisions:
                authors |= s.h.authors(subject, rev, s.n)
        bindings = {(s.record(r).get('binding') or {}).get('envelope') for r in s.records}
        attestations = stored_attestations(retained_objects(s), bindings - {None})
        known = set(authors) - {UNKNOWN}
        if lineage_class not in ('ATTESTED_FRESH', 'HUMAN_ATTESTED_FRESH') or not lineage or UNKNOWN in lineage:
            reasons.append('no authenticated closed fresh-session lineage')
        if actor in known or known.intersection(lineage):
            reasons.append('reader overlaps known authors')
        for author in sorted(known):
            if author in attestations:
                closure = lineage_closure(author, attestations[author], attestations)
                if UNKNOWN in closure or set(closure).intersection(lineage):
                    reasons.append('known author lineage is open or overlaps: ' + author)
            else:
                reasons.append('known author has no recorded session proof: ' + author)
        return {'eligible': not reasons, 'authors': sorted(authors), 'unknown': UNKNOWN in authors,
                'reasons': reasons}

    def result_reader(self, o, record):
        binding = record.get('binding') or {}
        return self.reader(o, actor=record['actor'], lineage_class=binding.get('lineage_class'),
                           lineage=binding.get('lineage') or [])

    def launch_reader(self, o, binding):
        """The actual selected launch, from the issuing/journal owner, before hand-out."""
        from ssds.admission.authenticate import lineage_closure, stored_attestations
        envelope, attestation = binding.get('envelope') or {}, binding.get('attestation') or {}
        bindings = {(self.s.record(r).get('binding') or {}).get('envelope') for r in self.s.records}
        attestations = stored_attestations(retained_objects(self.s), bindings - {None})
        lineage = lineage_closure(attestation['session'], attestation['input_sessions'], attestations) \
            if attestation else []
        return self.reader(o, actor=f"agent:{envelope.get('task_id')}/1",
                           lineage_class=envelope.get('lineage_class'), lineage=lineage)

    def reference_codes(self, record):
        """Step 2's requested frame and minimum basis; no optional-content refusal."""
        if record['kind'] != 'TASK_RESULT':
            return set()
        named = (record.get('binding') or {}).get('obligation')
        request = next((r for r in self.requests if r.obligation.id == named), None)
        if request is None:
            return set()
        frame = record['frame']
        codes = set()
        matches = frame == 'ADMITTED' if request.frame == 'ADMITTED' else \
            in_enactment_frame(self.s, frame, self.s.h.rebased(request.frame['transformation'], self.s.n)
                              or request.frame['transformation'])
        if not matches:
            codes.add('REF_TRANSFORMATION')
        w = self.w
        if isinstance(frame, dict):
            w = w.request_workflow(frame['transformation'], named) or w
        required = [{'mode': 'identity', 'target': {'record': request.report}, 'class': 'EXACT'}]
        required += [{'mode': 'content', 'target': {'unit': u, 'rev': rev}, 'class': 'EXACT'}
                     for u, rev in w.briefing.governing(request.obligation)]
        if any(entry not in record['basis'] for entry in required):
            codes.add('BASIS_MINIMUM')
        return codes
