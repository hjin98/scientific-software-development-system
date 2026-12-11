"""A14 missing-record source: S3 only, reading retained S0/S1/S2 facts.

Typed content is inert. No filesystem discovery, external I/O, scientific
classification, new policy evaluator or S2 dependency lives here.
"""
from __future__ import annotations

import json
from typing import Any

from ssds.ledger.read import missing_inventory, missing_question, missing_disposition


def inventory(record: dict) -> dict | None:
    value = (record.get('fields', {}).get('slots') or {}).get('missing_records')
    return value if record.get('schema') == 2 and missing_inventory(value) else None


def retained_objects(state: Any) -> dict:
    if '_missing_record_objects' not in state.__dict__:
        state.__dict__['_missing_record_objects'] = {digest: data
            for entry in state.h.chain.entries[:state.n + 1] for digest, data in entry.objects.items()}
    return state.__dict__['_missing_record_objects']


def retained_json(state: Any, digest: str) -> Any:
    data = retained_objects(state).get(digest)
    try:
        return json.loads(data) if data is not None else None
    except (ValueError, TypeError, UnicodeError, RecursionError):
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
    return value if missing_question(value) else None


def answer_question(w: Any, answer: dict) -> dict | None:
    """Recover an admitted answer's actual question even when its content is unavailable."""
    if answer['kind'] != 'HUMAN_DECISION' or 'obligation' not in (answer.get('target') or {}):
        return None
    from .workflow import Workflow
    at = w.s.position_of(answer['id'])
    before = Workflow.historical(w.s.h, at - 1)
    from .attention import Attentions
    classified = Attentions.of(before).classification()
    found = classified.attentions.get(answer['target']['obligation'])
    o = found[1] if found is not None else None
    rid = o.target.get('report') if o is not None else None
    return w.s.record(rid) if rid in w.s.records else None


def human_content(w: Any, answer: dict) -> tuple[dict, dict] | None:
    """Join only through the real question's HUMAN_ATTENTION identity, never prose."""
    if answer['kind'] != 'HUMAN_DECISION' or answer['outcome'] != 'ANSWER':
        return None
    ref = answer['fields'].get('content_ref') or {}
    value = retained_json(w.s, ref.get('digest'))
    if not missing_disposition(value):
        return None
    q = answer_question(w, answer)
    if q is None:
        return None
    content = question_content(w.s, q)
    if content is None or content['target'] != value['target'] \
            or any(r['target'] != content['target'] or r['gap'] not in content['gaps']
                   for r in value['resolutions']):
        return None
    return q, value


def subject_names(w: Any, subject: str) -> set[str]:
    """``subject`` and the former names and predecessors it has in the evaluated state, whose own declarations a
    prospective frame adds to the admitted ones."""
    from .queries import lineage
    names, pending = set(), [subject]
    while pending:
        name = pending.pop()
        if name not in names:
            names.add(name)
            pending += lineage(w, name)
            pending += getattr(w.s.view.structure.units.get(name), 'renamed_from', None) or ()
    return names


def carries(w: Any, subjects: set[str], subject: str) -> bool:
    """Some admitted or submitted state makes one of ``subjects`` the target subject or a predecessor of it."""
    from types import SimpleNamespace
    from .frames import frame_state
    if subjects & subject_names(w, subject):
        return True
    frames = (frame_state(w.s.h, w.s.n, named, w.s) for named in w.s.submissions)
    return any(s is not None and subjects & subject_names(SimpleNamespace(s=s), subject) for s in frames)


def typed_disposition(record: dict, objects: Any) -> dict | None:
    """The recognized typed content of a new human ``ANSWER`` (SD-290), or None: other content confers no disposition
    effect and owes none of these reference checks."""
    if record['schema'] != 2 or record['kind'] != 'HUMAN_DECISION' or record['outcome'] != 'ANSWER':
        return None
    data = objects.get((record['fields'].get('content_ref') or {}).get('digest'))
    try:
        value = json.loads(data) if data is not None else None
    except (ValueError, TypeError, UnicodeError, RecursionError):
        return None
    return value if missing_disposition(value) else None


def reference_codes(w: Any, record: dict, objects: Any = None) -> set[str]:
    """Held-prefix checks for a new typed result, and for a human answer's typed dispositions (SD-290). Co-submission
    cannot establish an earlier reference. Whether an answer matches its question is the projection's, never a refusal."""
    from ssds.ledger.read import submits
    value, human = inventory(record), False
    if value is None:
        value, human = typed_disposition(record, objects or {}), True
    if value is None:
        return set()
    s = w.s
    errors = set()
    tasks = {(s.record(r).get('binding') or {}).get('task') for r in s.records}
    tasks.update(s.record(r)['target']['task'] for r in s.of_kind('TASK_RESULT'))
    obligations = None

    def source(ref):
        nonlocal obligations
        if 'record' in ref and ref['record'] not in s.records:
            errors.add('REF_RECORD')
        if 'task' in ref and ref['task'] not in tasks:
            errors.add('REF_EXECUTION')
        if 'obligation' in ref:
            if obligations is None:
                obligations = w.known_obligation_ids()
            if ref['obligation'] not in obligations:
                errors.add('REF_OBLIGATION')

    for ref in () if human else value['coverage']['examined']:
        source(ref)
    for gap in () if human else value['entries']:
        missing = gap['missing']
        source({'record': missing['record']} if 'record' in missing else missing['expected']['anchor'])
        if gap['continuation'] is not None and gap['continuation'] not in s.records:
            errors.add('REF_RECORD')
    for resolution in value['resolutions']:
        root = resolution['gap']
        original = inventory(s.record(root['result'])) if root['result'] in s.records else None
        gap = next((g for g in original['entries'] if g['id'] == root['entry']), None) if original else None
        root_exists = gap is not None
        if not root_exists:
            errors.add('REF_RECORD')
        elif resolution['target'] not in gap['targets'] and not submits(record['target']) \
                and not carries(w, {t['subject'] for t in gap['targets']}, resolution['target']['subject']):
            # A carried gap is resolved at a later revision or new identity of a subject it names. The order of revisions
            # is the projection's to read (WRONG_TARGET), as is a frame this very result first submits.
            errors.add('REF_TARGET')
        if human and resolution['target'] != value['target']:
            errors.add('REF_TARGET')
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


# Explanation vocabulary is local to the source. It is neither the ledger's
# reason vocabulary nor the S-43 admission codes.
SOURCE_REASONS = frozenset({
    'SOURCE_NOT_CURRENT', 'NOT_ACTING', 'NONCONFORMANT', 'COVERAGE_NOT_COMPLETE',
    'WRONG_TARGET', 'WRONG_TASK', 'WRONG_KIND', 'NO_PASSING_REVIEW',
    'NONINDEPENDENT_SUBJECT', 'NONINDEPENDENT_ASSERTER', 'UNKNOWN_AUTHORSHIP',
    'EVIDENCE_UNAVAILABLE', 'NO_ROUTE', 'UNAUTHORIZED_HUMAN', 'QUESTION_BINDING',
    'CONTENT_UNREADABLE', 'NOT_EARLIER', 'REPLACEMENT_INVALID', 'CONFLICT', 'CARRY_UNSCREENED',
})


def _key(ref: dict) -> tuple[str, str]:
    return next(iter(ref.items()))


def _rkey(ref: dict):
    return tuple(sorted(ref.items()))


def _ref(key: tuple[str, str]) -> dict:
    return {key[0]: key[1]}


def _ordered(values):
    return sorted(values, key=lambda v: json.dumps(v, sort_keys=True, separators=(',', ':')))


class MissingRecords:
    """Finite A14 S3 source at an exact prefix/target, reading only S0-S2.

    Graph discovery precedes class/disposition evaluation. No Support predicate
    calls this owner. Index construction, historical-owner calls and the size of
    the returned object associations are additional to the O(V+E) graph walk.
    """

    def __init__(self, workflow: Any, target: dict):
        self.w, self.s, self.d, self.target = workflow, workflow.s, workflow.d, target
        from ssds.ledger.read import TARGET_TYPES
        if not TARGET_TYPES['triple'](target):
            raise ValueError('missing-record source requires an exact subject triple')
        self.retained = retained_objects(self.s)
        self.records = {rid: self.s.record(rid) for rid in self.s.records}
        self.graph: dict[tuple[str, str], set[tuple[str, str]]] = {}
        self.objects: dict[tuple[str, str], set[str]] = {}
        self.bound = {}
        self.tasks: dict[str, set[str]] = {}
        self.direct: set[tuple[str, str]] = set()
        self.carry: dict[tuple[str, str], dict] = {}
        self.views = {}
        self._object_links: dict[str, tuple[list[dict], list[dict]]] = {}
        self._build()

    def _triple(self, view, subject):
        if subject not in view.structure.units or not view.structure.units[subject].subject:
            return None
        return {'subject': subject, 'scope_id': view.scope_id(subject), 'rev': view.rev(subject)}

    def _view(self, rid, at=None):
        from .frames import frame_at, transformation_of
        record = self.records[rid]
        at = self.s.position_of(rid) if at is None else at
        key = (at, json.dumps(record['frame'], sort_keys=True))
        if key not in self.views:
            view = self.s.h.view(at)
            if isinstance(record['frame'], dict):
                x = transformation_of(self.s, record['frame']['transformation'])
                if x is not None:
                    frame = frame_at(self.s.h, at, x, self.s.enactment(x.id))
                    if frame.exists:
                        view = frame.view
            self.views[key] = view
        return self.views[key]

    def _witnesses(self, rid, bound):
        """``bound`` is bound to exactly this triple (SD-289). Naming a unit, a transformation or a plan item makes a
        record a source (``_names``), never a witness. A revising review names a subject revision; its scope is the one
        in force where its task was issued."""
        from .conformance import envelope_position
        from .coverage_requests import is_coverage
        if is_coverage(bound):
            request = self.w.coverage_requests.request_for(bound)
            return request is not None and request.applies(self.s) and bound.target == self.target
        target = bound.target
        if bound.kind != 'REVIEW_REVISION':
            return target == self.target
        if (target.get('subject'), target.get('rev')) != (self.target['subject'], self.target['rev']):
            return False
        issued = envelope_position(self.s.h, self.records[rid], self.s.position_of(rid))
        return self._triple(self._view(rid, issued), self.target['subject']) == self.target

    def _names(self, target, exact, view):
        """Only typed target shapes; no revision ordering or prose inference."""
        if not isinstance(target, dict):
            return False
        if target == exact or target.get('subject') == exact:
            return True
        if target.get('subject') == exact['subject'] and target.get('rev') == exact['rev']:
            return 'scope_id' not in target or target['scope_id'] == exact['scope_id']
        units = list(target.get('units') or []) + (list(target['scope']) if isinstance(target.get('scope'), list) else [])
        for claim in target.get('claim', ()):
            if isinstance(claim, dict) and self._piece_names(claim.get('unit'), claim.get('rev'), exact, view):
                return True
        if 'from' in target and 'to' in target and any(
                self._piece_names(target.get('unit'), target[edge], exact, view) for edge in ('from', 'to')):
            return True
        if 'unit' in target and target.get('rev') == exact['rev']:
            units.append(target['unit'])
        return any(u in view.structure.units and view.structure.subj(u) == exact['subject']
                   and self._triple(view, exact['subject']) == exact for u in units)

    def _piece_names(self, unit, rev, exact, view):
        candidates = [view]
        candidates += [self.s.h.view(k) for k in range(self.s.n + 1)
                       if self._triple(self.s.h.view(k), exact['subject']) == exact]
        if self._triple(self.s.view, exact['subject']) == exact:
            candidates.append(self.s.view)
        return any(unit in v.structure.units and v.structure.subj(unit) == exact['subject']
                   and v.rev(unit) == rev and self._triple(v, exact['subject']) == exact for v in candidates)

    def _edge(self, source, target):
        self.graph.setdefault(source, set()).add(target)
        self.graph.setdefault(target, set())

    def _retained_edges(self, digest):
        """Only already recognized retained content contracts, never arbitrary JSON."""
        if digest in self._object_links:
            return self._object_links[digest]
        value = retained_json(self.s, digest)
        sources, objects = [], []
        from ssds.ledger.read import source_links, is_digest, slot_value_ok
        if isinstance(value, dict) and value.get('format') in ('ssds-gate-preview/pre-source', 'ssds-gate-core/1'):
            # The existing preview is a disclosure source, never a witness.
            for section in ('required_evidence', 'revision_assessments', 'adverse_and_states',
                            'disclosures', 'earlier_decisions'):
                data = value.get(section)
                rows = data.get('rows', ()) if isinstance(data, dict) else ()
                for row in rows if isinstance(rows, list) else ():
                    if not isinstance(row, dict):
                        continue
                    if is_digest(row.get('source_record')):
                        sources.append({'record': row['source_record']})
                    if isinstance(row.get('record'), dict) and is_digest(row['record'].get('id')) \
                            and row['record']['id'] in self.records:
                        refs, content = source_links(self.records[row['record']['id']])
                        sources += refs
                        objects += content
                    if slot_value_ok('claims', {'ref': row.get('artifact_ref')}):
                        objects.append(row['artifact_ref'])
            if value.get('format') == 'ssds-gate-core/1':
                # Typed source identities and qualification evidence are retained
                # sources, never coverage witnesses or instructions.
                from ssds.ledger.read import source_ref
                missing = value.get('missing_records')
                source_rows = missing.get('sources') if isinstance(missing, dict) else None
                for row in source_rows if isinstance(source_rows, list) else ():
                    if isinstance(row, dict) and source_ref(row.get('source')):
                        sources.append(row['source'])
                context = value.get('context')
                digest = context.get('qualification_ref') if isinstance(context, dict) else None
                if is_digest(digest):
                    objects.append({'store': 'LEDGER', 'digest': digest})
        # Unrecognized content remains retained inert data.
        self._object_links[digest] = sources, objects
        return sources, objects

    def _predecessors(self):
        from .workflow import Workflow
        subject = self.target['subject']
        positions = [k for k in range(self.s.n + 1)
                     if self._triple(self.s.h.view(k), subject) == self.target]
        if self._triple(self.s.view, subject) == self.target:
            # The evaluated state holds T, a prospective frame's first or restored one included: its own declared
            # renames carry the former name's sources, though no admitted structure declares them yet.
            cut, at = self.s.n, self.w
        elif positions:
            cut = max(positions)
            at = Workflow.historical(self.s.h, cut)
        else:
            return []
        names = subject_names(at, subject)
        found = {}
        for k in range(cut + 1):
            view = self.s.h.view(k)
            for name in names:
                triple = self._triple(view, name)
                if triple is not None and triple != self.target:
                    found[tuple(triple.items())] = triple
        return _ordered(found.values())

    def _build(self):
        from ssds.ledger.read import source_links
        from .conformance import envelope_position, issued_obligation
        predecessors = self.predecessors = self._predecessors()
        direct_seeds, carry_seeds = set(), {}
        reverse_reports = {}
        availability = {}
        for request in self.w.coverage_requests.requests:
            report = ('record', request.report)
            if request.target == self.target:
                direct_seeds.add(report)
            elif request.target in predecessors:
                carry_seeds[report] = request.target
            if request.target == self.target or request.target in predecessors:
                self._edge(report, ('object', request.digest))
                self._edge(report, ('obligation', request.obligation.id))
        # Indexes are built once over the readable prefix; refused objects are
        # not admitted sources or gap roots.
        for rid, record in self.records.items():
            key, view = ('record', rid), self._view(rid)
            self.graph.setdefault(key, set())
            refs, content = source_links(record, self.retained)
            from .realization import basis_records
            for basis in self.d.entries(rid):
                if basis['mode'] == 'execution':
                    refs.extend({'record': dep} for dep in basis_records(basis['target']))
            for ref in refs:
                self._edge(key, _key(ref))
            self.objects[key] = {ref['digest'] for ref in content}
            for ref in content:
                self._edge(key, ('object', ref['digest']))
            binding = record.get('binding') or {}
            if binding.get('task'):
                task = binding['task']
                self.tasks.setdefault(task, set()).add(rid)
                self._edge(key, ('task', task))
                self._edge(('task', task), key)
                if binding.get('envelope'):
                    self._edge(('task', task), ('object', binding['envelope']))
                if binding.get('obligation'):
                    obligation = ('obligation', binding['obligation'])
                    self._edge(('task', task), obligation)
                    self._edge(obligation, ('task', task))
                issue = envelope_position(self.s.h, record, self.s.position_of(rid))
                self.bound[rid] = issued_obligation(self.s.h, binding.get('obligation'), issue, record['frame'])
            if record['kind'] == 'TASK_RESULT':
                self.bound[rid] = self.w.conformance(rid).bound
                if record['actor_class'] == 'HUMAN' and record['binding'] is None:
                    from .human_carrier import carrier_for_record
                    carrier = carrier_for_record(self.s, rid)
                    if carrier is not None:
                        self.tasks.setdefault(carrier.task, set()).update((carrier.result, carrier.amendment))
                        for member in (carrier.result, carrier.amendment):
                            self._edge(('task', carrier.task), ('record', member))
                            self._edge(('record', member), ('task', carrier.task))
                        self._edge(('task', carrier.task), ('obligation', carrier.obligation.id))
                        self._edge(('obligation', carrier.obligation.id), ('task', carrier.task))

            bound = self.bound.get(rid)
            from .judgment import is_work
            pieces = self.d.j.judged_content(rid) if is_work(record) else self.d.j.produced_content(rid)
            matches = lambda t: self._names(record['target'], t, view) or \
                bound is not None and self._names(bound.target, t, view) or \
                any(self._piece_names(unit, rev, t, view) for unit, rev in pieces)
            if matches(self.target):
                direct_seeds.add(key)
            for previous in predecessors:
                if matches(previous):
                    carry_seeds.setdefault(key, previous)
            value = inventory(record)
            if value is not None:
                if any(self.target in gap['targets'] for gap in value['entries']) \
                        or any(r['target'] == self.target for r in value['resolutions']):
                    direct_seeds.add(key)
                for previous in predecessors:
                    if any(previous in gap['targets'] for gap in value['entries']) \
                            or any(r['target'] == previous for r in value['resolutions']):
                        carry_seeds.setdefault(key, previous)
            if record['kind'] == 'HUMAN_QUESTION':
                content = question_content(self.s, record)
                if content is not None and content['target'] == self.target:
                    direct_seeds.add(key)
            if record['kind'] == 'HUMAN_DECISION':
                question = answer_question(self.w, record)
                if question is not None:
                    self._edge(key, ('record', question['id']))
                    self._edge(('record', question['id']), key)
                    content = question_content(self.s, question)
                    if content is not None and content['target'] == self.target:
                        direct_seeds.add(key)
            if record['kind'] in {'FINDING', 'BLOCKER', 'HUMAN_QUESTION', 'AMENDMENT_REQUEST',
                                  'CHALLENGE', 'ADJUDICATION', 'WITHDRAWAL', 'RISK_OVERRIDE'}:
                aimed = record['target'] or {}
                for ref in [aimed.get('record'), *aimed.get('records', ())]:
                    if ref in self.records:
                        reverse_reports.setdefault(('record', ref), set()).add(key)
            if record['kind'] == 'AVAILABILITY':
                availability.setdefault(('object', record['target']['digest']), set()).add(key)
        # Required evidence and all explicit modes of its basis are sources.
        for row in self.w.briefing.required_evidence(self.target['subject']):
            direct_seeds.update(('record', r['assessment']) for r in row['records'])
        for source, reports in reverse_reports.items():
            for report in reports:
                self._edge(source, report)
        for source, reports in availability.items():
            for report in reports:
                self._edge(source, report)
        # Observations on one typed content identity are one finite series.
        # Follow their record identities, not an invented retained payload: an
        # unavailable artifact may itself be the omission being classified.
        # A star visits the whole series with O(k) edges, regardless of order.
        for reports in availability.values():
            hub = min(reports)
            for report in reports - {hub}:
                self._edge(hub, report)
                self._edge(report, hub)
        # Object expansion is typed and visited independently of source paths.
        pending = [record['target']['core'] for record in self.records.values()
                   if record['kind'] == 'GATE_DECISION']
        seen = set()
        while pending:
            digest = pending.pop()
            if digest in seen:
                continue
            seen.add(digest)
            refs, content = self._retained_edges(digest)
            for ref in refs:
                self._edge(('object', digest), _key(ref))
            for ref in content:
                self._edge(('object', digest), ('object', ref['digest']))
                # Child content stays opaque; actual earlier gate records supply their own typed edges.
        adjacency = {key: tuple(sorted(edges, reverse=True)) for key, edges in self.graph.items()}

        def walk(seeds, carry=False):
            visited, queue = set(), list(sorted(seeds, reverse=True))
            origins = dict(seeds) if carry else {}
            while queue:
                key = queue.pop()
                if key in visited:
                    continue
                visited.add(key)
                if carry:
                    self.carry[key] = origins[key]
                for to in adjacency.get(key, ()):
                    if carry:
                        origins.setdefault(to, origins[key])
                    if to not in visited:
                        queue.append(to)
            return visited
        self.direct = walk(direct_seeds)
        walk(carry_seeds, True)
        self.population = {k for k in self.direct | self.carry.keys() if k[0] != 'object'}

    def _linked_objects(self, key):
        seen, todo = set(), [to for to in self.graph.get(key, ()) if to[0] == 'object']
        while todo:
            obj = todo.pop()
            if obj[1] in seen:
                continue
            seen.add(obj[1])
            todo.extend(to for to in self.graph.get(obj, ()) if to[0] == 'object')
        return sorted(seen)

    def _available(self, key):
        if key[0] == 'record' and key[1] not in self.records:
            return 'UNAVAILABLE'
        if key[0] == 'task' and key[1] not in self.tasks:
            return 'UNKNOWN'
        objects = self._linked_objects(key)
        if any(self.d.a.availability(d) == 'UNAVAILABLE' for d in objects):
            return 'UNAVAILABLE'
        if any(d not in self.retained for d in objects):
            return 'UNKNOWN'
        return 'AVAILABLE'

    def _current_reasons(self, rid, conformant=False):
        from .state import T
        reasons = set()
        if not self.s.acts(rid):
            reasons.add('NOT_ACTING')
        if self.d.source_value(rid) != T:
            reasons.add('SOURCE_NOT_CURRENT')
        if conformant and not self.w.conformance(rid).clean:
            reasons.add('NONCONFORMANT')
        return reasons

    def _asserters(self, root):
        from .state import UNKNOWN
        record = self.records[root['result']]
        if record['actor_class'] == 'HUMAN':
            return frozenset({record['actor']})
        binding = record.get('binding') or {}
        lineage = set(binding.get('lineage') or ())
        if binding.get('lineage_class') not in ('ATTESTED_FRESH', 'HUMAN_ATTESTED_FRESH') or not lineage:
            lineage.add(UNKNOWN)
        return frozenset(lineage | {record['actor']})

    def _reviews(self, result, root=None):
        """Own authenticated task, exact subject review, and the real independence owner."""
        record = self.records[result]
        binding = record.get('binding') or {}
        candidates = [rid for rid in self.tasks.get(binding.get('task'), ())
                      if self.records[rid]['kind'] == 'REVIEW' and self.records[rid]['outcome'] == 'PASS'
                      and self.records[rid]['target'] == self.target
                      and (self.records[rid].get('binding') or {}).get('envelope') == binding.get('envelope')
                      and self.s.position_of(rid) == self.s.position_of(result)]
        rejected = set()
        for rid in sorted(candidates):
            reasons = self._current_reasons(rid)
            subject = self.target['subject']
            if subject in self.s.view.structure.units and self.s.view.structure.kind(subject) in ('D1', 'D2') \
                    and self.s.mode(subject) == 'NATIVE' \
                    and self.s.runs.named(rid, subject) != self.s.runs.rid(subject):
                reasons.add('WRONG_TARGET')
            authors = self.d.j.judged_authors(rid, self.s.position_of(rid))
            if not self.d.j.independent_of(rid, authors):
                reasons.add('NONINDEPENDENT_SUBJECT')
            if root is not None and not self.d.j.independent_of(rid, self._asserters(root)):
                reasons.add('NONINDEPENDENT_ASSERTER')
            if not reasons:
                return rid, set()
            rejected |= reasons
        return None, rejected | {'NO_PASSING_REVIEW'}

    def _resolution_rows(self):
        from .attention import Attentions, QUESTION
        from .state import policy_at
        rows = []
        for rid in sorted(k[1] for k in self.population if k[0] == 'record' and k[1] in self.records):
            record, value = self.records[rid], inventory(self.records[rid])
            joined = human_content(self.w, record) if record['kind'] == 'HUMAN_DECISION' else None
            if value is None and joined is None:
                continue
            human = joined is not None
            resolutions = joined[1]['resolutions'] if human else value['resolutions']
            for resolution in resolutions:
                if resolution['target'] != self.target:
                    continue
                root = resolution['gap']
                original = inventory(self.records.get(root['result'], {}))
                root_exists = original is not None and any(g['id'] == root['entry'] for g in original['entries'])
                reasons = self._current_reasons(rid, not human)
                route, supporting = 'PROPOSED', None
                if not root_exists:
                    reasons.add('REPLACEMENT_INVALID')
                elif not any(t == self.target or t in self.predecessors for t in
                             next(g for g in original['entries'] if g['id'] == root['entry'])['targets']):
                    reasons.add('WRONG_TARGET')
                elif self.s.position_of(root['result']) >= self.s.position_of(rid):
                    reasons.add('NOT_EARLIER')
                if human:
                    route = 'HUMAN'
                    question = joined[0]
                    if Attentions.of(self.w).count(record['target']['obligation'], QUESTION).counted != rid:
                        reasons.add('QUESTION_BINDING')
                    subject = self.target['subject']
                    domain = self.s.view.structure.domain(subject) if subject in self.s.view.structure.units else None
                    at = self.s.position_of(rid)
                    then = policy_at(self.s.h, at)
                    def eligible(policy):
                        return policy is not None and (record['actor'] == policy.get(domain, 'owner', None)
                            or record['actor'] in policy.get(domain, 'missing_record_stakeholders', ()))
                    if record['actor_class'] != 'HUMAN' or not eligible(self.s.policy) or not eligible(then) \
                            or record['actor'] not in self.d.a.trust.humans:
                        reasons.add('UNAUTHORIZED_HUMAN')
                    if not self.d.j.independent_of_subject(rid, self.target):
                        reasons.add('NONINDEPENDENT_SUBJECT')
                    if root_exists and not self.d.j.independent_of(rid, self._asserters(root)):
                        reasons.add('NONINDEPENDENT_ASSERTER')
                    supporting = rid
                    if self._available(('record', question['id'])) != 'AVAILABLE':
                        reasons.add('CONTENT_UNREADABLE')
                else:
                    review, why = self._reviews(rid, root if root_exists else None)
                    reasons |= why
                    if review is not None:
                        route, supporting = 'REVIEW', review
                    bound = self.bound.get(rid)
                    if bound is None or (record.get('binding') or {}).get('role') != 'REVIEWER':
                        reasons.add('WRONG_TASK')
                if self._available(('record', rid)) != 'AVAILABLE' or any(
                        evidence not in self.records or self._available(('record', evidence)) != 'AVAILABLE'
                        for evidence in resolution['evidence']):
                    reasons.add('EVIDENCE_UNAVAILABLE')
                # A retained evidence record must locate content for RECOVERED.
                # Scientific sufficiency remains with its reviewer/human.
                if resolution['action'] == 'RECOVERED':
                    # A retained AVAILABLE observation is data about its old
                    # prefix. Current recovery cannot ignore the real owner's
                    # later UNAVAILABLE fact, even when the observation has no
                    # payload ContentRef of its own.
                    if any(self.records[e]['kind'] == 'AVAILABILITY'
                           and self.records[e]['outcome'] == 'AVAILABLE'
                           and self.d.a.availability(self.records[e]['target']['digest']) != 'AVAILABLE'
                           for e in resolution['evidence'] if e in self.records):
                        reasons.add('EVIDENCE_UNAVAILABLE')
                    located = any(self.records[e]['kind'] in ('REALIZATION', 'AVAILABILITY')
                                  and self.records[e].get('outcome') in ('COMPLETE', 'AVAILABLE')
                                  or bool(self._linked_objects(('record', e))) for e in resolution['evidence']
                                  if e in self.records)
                    if not located:
                        reasons.add('EVIDENCE_UNAVAILABLE')
                rows.append({'ref': {'answer' if human else 'result': rid, 'resolution': resolution['id']},
                             'value': resolution, 'actor': record['actor'],
                             'task': (record.get('binding') or {}).get('task'), 'frame': record['frame'],
                             'position': self.s.position_of(rid), 'route': route, 'supporting_record': supporting,
                             'effective': not reasons, 'reasons': sorted(reasons)})
        # Replacement validity is checked before any predecessor is suppressed.
        by_ref = {_rkey(row['ref']): row for row in rows}
        for row in rows:
            for ref in row['value']['replaces']:
                old = by_ref.get(_rkey(ref))
                if old is None or old['position'] >= row['position'] \
                        or old['value']['gap'] != row['value']['gap'] or old['value']['target'] != row['value']['target']:
                    row['effective'] = False
                    row['reasons'] = sorted(set(row['reasons']) | {'REPLACEMENT_INVALID'})
        return rows

    def _roots(self, dispositions):
        rows = []
        for key in sorted(self.population):
            if key[0] != 'record' or key[1] not in self.records:
                continue
            rid, record = key[1], self.records[key[1]]
            value = inventory(record)
            if value is None:
                continue
            for assertion in value['entries']:
                direct = self.target in assertion['targets']
                if not direct and not any(t in self.predecessors for t in assertion['targets']):
                    continue
                gap = {'result': rid, 'entry': assertion['id']}
                history = [row for row in dispositions if row['value']['gap'] == gap]
                effective = [row for row in history if row['effective']]
                suppressed = {_rkey(ref) for row in effective for ref in row['value']['replaces']}
                tips = [row for row in effective if _rkey(row['ref']) not in suppressed]
                kinds = {(row['value']['action'], row['value'].get('class')) for row in tips}
                state, applicability, cls = ('OPEN', 'DIRECT', assertion['class']) if direct else ('CARRY', 'CARRY', None)
                if len(kinds) > 1:
                    state, cls = 'CONFLICT', assertion['class']
                elif kinds:
                    action, changed = next(iter(kinds))
                    state, applicability, cls = ('OPEN', 'DIRECT', changed) if action == 'RECLASSIFY' \
                        else ('RESOLVED', 'NOT_APPLICABLE' if action == 'NOT_APPLICABLE' else 'DIRECT', None)
                anchor = assertion['missing']
                ref = {'record': anchor['record']} if 'record' in anchor else anchor['expected']['anchor']
                native = set()
                if 'record' in ref and ref['record'] in self.records:
                    source_record = self.records[ref['record']]
                    if source_record['kind'] not in ('LEGACY_ACCEPTANCE', 'EXTERNAL_ACCEPTANCE', 'EXTERNAL_CONSULTATION'):
                        native.add(source_record['actor'])
                elif 'task' in ref:
                    native |= {self.records[r]['actor'] for r in self.tasks.get(ref['task'], ())}
                rows.append({'gap': gap, 'target': self.target, 'assertion': assertion, 'classifier': record['actor'],
                             'native_asserters': sorted(native), 'native_asserter_unknown': not bool(native),
                             'source_result': rid, 'source_task': record['target']['task'],
                             'frame': record['frame'], 'position': self.s.position_of(rid),
                             'applicability': applicability, 'effective_class': cls, 'state': state,
                             'tips': _ordered(row['ref'] for row in tips),
                             'history': [row['ref'] for row in sorted(history, key=lambda row: (row['position'], str(row['ref'])))]})
        return rows

    def _witness_rows(self):
        rows = []
        for key in sorted(self.population):
            if key[0] != 'record' or key[1] not in self.records or self.records[key[1]]['kind'] != 'TASK_RESULT':
                continue
            rid, record = key[1], self.records[key[1]]
            value, bound = inventory(record), self.bound.get(key[1])
            reasons = self._current_reasons(rid, True)
            if value is None or value['coverage']['state'] != 'COMPLETE':
                reasons.add('COVERAGE_NOT_COMPLETE')
            kind = bound.kind if bound is not None else None
            from .coverage_requests import is_coverage
            original = rid
            visited = set()
            while bound is not None and bound.kind == 'REVALIDATE' and original not in visited:
                visited.add(original)
                original = bound.target.get('record')
                bound = self.bound.get(original)
            kind = bound.kind if bound is not None else None
            if is_coverage(bound) and not self.w.coverage_requests.result_reader(bound, record)['eligible']:
                reasons.add('NO_ROUTE')
            # A reviewer's ACCEPT(T) task is bound to exactly T; its co-submitted eligible REVIEW of T makes its result a
            # subject-triple review (catalogue §13.5). Its ACCEPTANCE is not needed and adds nothing here.
            if kind not in ('INVESTIGATE', 'REVIEW', 'REREVIEW', 'REVIEW_REVISION') \
                    and not (kind == 'ACCEPT' and self._reviews(original)[0] is not None):
                reasons.add('WRONG_KIND')
            if bound is None:
                reasons.add('WRONG_TASK')
            elif not self._witnesses(original, bound):
                reasons.add('WRONG_TARGET')
            if kind in ('REVIEW', 'REREVIEW', 'REVIEW_REVISION', 'ACCEPT') \
                    and not self.d.j.independent_of_subject(rid, self.target):
                reasons.add('NONINDEPENDENT_SUBJECT')
            subject = self.target['subject']
            if subject in self.s.view.structure.units and self.s.view.structure.kind(subject) in ('D1', 'D2') \
                    and self.s.mode(subject) == 'NATIVE' \
                    and self.s.runs.named(rid, subject) != self.s.runs.rid(subject):
                reasons.add('WRONG_TARGET')
            binding = record.get('binding') or {}
            examined = value['coverage']['examined'] if value else []
            at = self.s.position_of(rid)
            for ref in examined:
                rkey = _key(ref)
                if rkey[0] == 'record' and (rkey[1] not in self.records or self.s.position_of(rkey[1]) >= at):
                    reasons.add('NOT_EARLIER')
                if rkey[0] == 'task' and not any(self.s.position_of(r) < at for r in self.tasks.get(rkey[1], ())):
                    reasons.add('NOT_EARLIER')
            if self._available(key) != 'AVAILABLE':
                reasons.add('EVIDENCE_UNAVAILABLE')
            exempt = []
            if not reasons:
                exempt = [{'task': binding['task']}]
                exempt += [{'record': r} for r in self.tasks.get(binding['task'], ())
                           if self.s.position_of(r) == at and (self.records[r].get('binding') or {}).get('envelope')
                           == binding.get('envelope')]
            rows.append({'result': rid, 'task': binding.get('task'), 'eligible': not reasons,
                         'examined': _ordered(examined), 'exempt': _ordered(exempt), 'reasons': sorted(reasons)})
            if is_coverage(bound):
                rows[-1]['reader'] = self.w.coverage_requests.result_reader(bound, record)
        return rows

    def project(self):
        dispositions = self._resolution_rows()
        roots = self._roots(dispositions)
        witnesses = self._witness_rows()
        examined = {_key(ref) for row in witnesses if row['eligible'] for ref in row['examined']}
        exempt = {_key(ref) for row in witnesses if row['eligible'] for ref in row['exempt']}
        unavailable = {key for key in self.population if self._available(key) != 'AVAILABLE'}
        unexamined = self.population - examined - exempt
        carry = []
        for key, predecessor in sorted(self.carry.items()):
            if key[0] == 'object':
                continue
            affected = [row for row in roots if row['source_result'] == key[1]] if key[0] == 'record' else []
            tips = [tip for row in affected for tip in row['tips'] if row['applicability'] != 'CARRY'
                    and row['state'] != 'CONFLICT']
            classified = any(row['eligible'] and any(self.target in gap['targets'] and
                            gap['missing'].get('expected', {}).get('anchor') == _ref(key)
                            for gap in inventory(self.records[row['result']])['entries']) for row in witnesses)
            screened = all(row['applicability'] != 'CARRY' and row['state'] != 'CONFLICT' for row in affected) \
                if affected else key in examined or key in exempt
            record = self.records.get(key[1]) if key[0] == 'record' else None
            question = question_content(self.s, record) if record is not None and record['kind'] == 'HUMAN_QUESTION' else None
            # A typed question explicitly binds these roots at T. Its coarse
            # units target can also be in predecessor content; retain that
            # route, without inventing a second unclassified gap in the question.
            local_question = question is not None and question['target'] == self.target
            if record is not None and not affected and not local_question and record['kind'] in (
                    'FINDING', 'BLOCKER', 'AMENDMENT_REQUEST', 'HUMAN_QUESTION', 'CHALLENGE'):
                screened = screened and classified
            carry.append({'source': _ref(key), 'predecessor': predecessor, 'target': self.target,
                          'disposition': _ordered(tips)[0] if tips else None, 'screened': screened})
        conflicts = [row['gap'] for row in roots if row['state'] == 'CONFLICT']
        old_unanswered = any(key[0] == 'record' and key[1] in self.records
                             and self.records[key[1]]['kind'] == 'TASK_RESULT'
                             and inventory(self.records[key[1]]) is None for key in unexamined)
        unknown = bool(unavailable or old_unanswered or any(not row['screened'] for row in carry) or conflicts)
        eligible = any(row['eligible'] for row in witnesses)
        state = 'UNKNOWN' if unknown or not eligible else 'PARTIAL' if unexamined else 'COMPLETE'
        inventories, required, unanswered, limits = [], [], [], []
        for key in sorted(self.population):
            if key[0] != 'record' or key[1] not in self.records or self.records[key[1]]['kind'] != 'TASK_RESULT':
                continue
            rid, record = key[1], self.records[key[1]]
            value = (record.get('fields', {}).get('slots') or {}).get('missing_records')
            typed = inventory(record)
            # Every record in this readable prefix has its exact body. Missing
            # linked content is disclosed separately; it never erases this value.
            inventories.append({'result': rid, 'task': record['target']['task'],
                                'actor': record['actor'], 'frame': record['frame'], 'position': self.s.position_of(rid),
                                'state': 'TYPED' if typed else 'UNANSWERED', 'value': value})
            if record['schema'] == 2:
                required.append(rid)
            if typed is None:
                unanswered.append(rid)
            elif typed['coverage']['basis'] not in limits:
                limits.append(typed['coverage']['basis'])
                limits.extend(ref for ref in typed['coverage']['unexamined'] if ref not in limits)
        return {'selection': 'missing-records/1', 'target': self.target,
                'sources': [{'source': _ref(key), 'population': 'DIRECT' if key in self.direct else 'CARRY',
                             'objects': self._linked_objects(key), 'availability': self._available(key)}
                            for key in sorted(self.population)],
                'inventories': inventories, 'roots': roots, 'dispositions': dispositions, 'witnesses': witnesses,
                'coverage': {'state': state, 'examined': _ordered(_ref(k) for k in examined),
                             'unexamined': _ordered(_ref(k) for k in unexamined),
                             'unavailable': _ordered(_ref(k) for k in unavailable),
                             'required_results': sorted(required), 'unanswered_results': sorted(unanswered),
                             'conflicts': _ordered(conflicts), 'search_limits': _ordered(limits)},
                'carry': carry}


def missing_records(workflow: Any, target: dict) -> dict:
    """One finite source projection; Admission and S2 retain their own authority."""
    return MissingRecords(workflow, target).project()


def gate_exclusions(workflow: Any, target: dict) -> dict[str, list[dict]]:
    """S-43's independent U terms with exact source attribution.

    Keys are required_evidence, missing_records and coverage; Admission owns
    their translation to refusal codes.

    This S3 read does not grant a gate, classify scientific content, or feed S2.
    Admission step 7 owns whether this read is applicable to a new decision.
    """
    source = missing_records(workflow, target)
    out = {}
    # The frozen Briefing reader labels an ev=P disagreement 'provisional'
    # before considering its individual assessment statuses. Read those real
    # dispute facts too; do not mistake a required disputed obligation for an
    # ordinary qualification. Historical stale rows beside holding evidence
    # alone are not an exclusion. A counting failure with no passing assessment
    # ('failing') is disputed evidence too: undisputed(s, e) < T (§5.5, §6.10).
    evidence = [row for row in workflow.briefing.required_evidence(target['subject'])
                if row['status'] in ('UNAVAILABLE', 'disputed', 'stale', 'failing')
                or row['status'] == 'provisional' and (
                    any(record['status'] == 'disputed' for record in row['records'])
                    or any(workflow.d.a.unavailable_needed(workflow.d.a.real(rid))
                           for rid in row['via'] if workflow.d.a.real(rid) is not None))]
    if evidence:
        out['required_evidence'] = evidence
    roots = [row for row in source['roots']
             if (row['state'] == 'OPEN' and row['applicability'] == 'DIRECT' or row['state'] == 'CONFLICT')
             and row['effective_class'] in ('MATERIAL_UNCERTAINTY', 'BLOCKER')]
    if roots:
        out['missing_records'] = roots
    coverage = source['coverage']
    if coverage['state'] != 'COMPLETE':
        out['coverage'] = [{'coverage': coverage, 'carry': source['carry']}]
    return out
