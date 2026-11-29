"""SD-279 settled batch 13; SD-280/S-42 proposed batch 15 design, SSDP 7.2.1.
No production imports or ledger access.

Owners: G2 revision 14 S-38 and A14 as applied (SD-272/279); S-42 is a proposed extension.
A14 decided-form provenance: PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md:
SD-261 (C75 option A) and SD-262 (C76 option A with option C, the human route), record item 145.
Options not chosen survive only as wrong readings: 'c75_b_trigger_only' (C75 B), 'self_relief'
(C76 B, the asserting lineage clearing its own entry) and 'review_only_a' (C76 A without C).
'all_slots_narrative' is catalogue 13.5's general slot alternative left applying to this slot (review C2-B1).
Symbols stand for already authenticated, admitted identities. Currentness, independence,
frame action, reference qualification and recovered availability are fixture inputs,
not implementations or qualifications of those real owners. P is an explicit finite
source graph: the model checks closure/coverage, not production target discovery.
"""
from dataclasses import dataclass
from fnmatch import fnmatchcase
import re

CLASSES = frozenset({'NON_MATERIAL_LIMITATION', 'MATERIAL_UNCERTAINTY', 'BLOCKER',
                     'PROVISIONAL_CONTINUATION', 'PROSPECTIVE_RETENTION_TRIGGER'})
EXCLUDING = frozenset({'MATERIAL_UNCERTAINTY', 'BLOCKER'})
Target = tuple[str, str, str]
# Explicit fixture predecessor facts, never lexical comparison of revision identities.
REVISION_PREDECESSORS = ((('s', 'scope', 'r1'), ('s', 'scope', 'r2')),)
WITNESS_KINDS = frozenset({'INVESTIGATE', 'REVIEW', 'REVALIDATE'})


@dataclass(frozen=True)
class ClearancePolicy:
    """S-42 fixture policy already selected at the evaluated head, not an adoption implementation.

    human identities/authorship/ordinary eligibility remain supplied facts. The parser checks
    syntax only: a well-formed unknown id cannot authenticate or confer relief.
    present=False represents an absent key; TOML has no null value.
    """
    domain: str = 'D3'
    owner: str = 'human:owner'
    present: bool = False
    members: object = None
    system: str = '/4'


def stakeholder_key(policy, reading='proposed'):
    """Symbolic grammar verdict mapped to S-42's proposed adoption refusal, not Admission.

    A real parser returns an error; the unbuilt adoption validator must emit SCHEMA_POLICY.
    """
    if not policy.present:
        return 'PARSED', ()
    if policy.system != '/4' and reading != 'stakeholder_old_system':
        return 'SCHEMA_POLICY', ()
    values = policy.members
    if (not isinstance(values, list)
            or not all(isinstance(v, str) and re.fullmatch(r'human:[\x21-\x7e]{1,200}', v)
                       and (reading == 'stakeholder_glob_expansion'
                            or not any(c in v for c in '*?[]')) for v in values)
            or len(set(values)) != len(values)):
        return 'SCHEMA_POLICY', ()
    return 'PARSED', tuple(sorted(values))


def clearance_permission(policy, actor, domain, authenticated_humans, reading='proposed', *, gate_holder=False):
    """Only policy qualification for the existing human route, never a gate/record admission."""
    status, members = stakeholder_key(policy, reading)
    if status != 'PARSED' or (policy.system != '/4' and reading != 'stakeholder_old_system'):
        return False
    if domain != policy.domain or actor not in authenticated_humans:
        return False
    if reading == 'stakeholder_holder_bars' and gate_holder:
        return False
    return (actor == policy.owner or actor in members or reading == 'stakeholder_trusted_default'
            or (reading == 'stakeholder_holder_admits' and gate_holder)
            or (reading == 'stakeholder_glob_expansion' and any(fnmatchcase(actor, m) for m in members)))


def cached_stakeholder_key(cache, policy_digest, policy, reading='proposed'):
    """Grammar cache discriminator only; not a production cache or policy digest calculator.

    A digest denotes identical wire bytes in the fixtures. Effective permission is never
    cached here: trust, selected policy/head and independent route facts are evaluated anew.
    """
    key = (policy_digest,) if reading == 'stakeholder_digest_only' else (policy.system, 'S-42', policy_digest)
    if key not in cache:
        cache[key] = stakeholder_key(policy)
    return cache[key]


def nonempty(x):
    return isinstance(x, str) and bool(x)


def unique_strings(x, nonempty_list=False):
    return (isinstance(x, list) and all(nonempty(v) for v in x)
            and len(set(x)) == len(x) and (bool(x) or not nonempty_list))


def target(x):
    return isinstance(x, tuple) and len(x) == 3 and all(nonempty(v) for v in x)


def slot_shape(value):
    """Symbolic closed form; empty/non-typed disclosures are unanswered, not schema-valid inventories."""
    if value is None or value in ('', [], {}):
        return 'UNANSWERED'
    if isinstance(value, dict) and ('none' in value or 'ref' in value):
        if set(value) == {'ref'} and nonempty(value['ref']):
            return 'UNANSWERED'
        if (set(value) <= {'none', 'because'} and value.get('none') in
                ('NONE_FOUND', 'NONE_MADE', 'NOT_APPLICABLE')
                and ('because' not in value or nonempty(value['because']))):
            return 'UNANSWERED'
        return 'SHAPE'
    if not isinstance(value, dict) or set(value) != {'coverage', 'entries', 'resolutions'}:
        return 'SHAPE'
    c = value['coverage']
    if not isinstance(c, dict) or set(c) != {'state', 'examined', 'unexamined', 'basis'}:
        return 'SHAPE'
    if (not isinstance(c['state'], str) or c['state'] not in {'COMPLETE', 'PARTIAL', 'UNKNOWN'} or not nonempty(c['basis'])
            or not unique_strings(c['examined']) or not unique_strings(c['unexamined'])
            or (c['state'] == 'COMPLETE') != (not c['unexamined'])):
        return 'SHAPE'
    if not isinstance(value['entries'], list) or not isinstance(value['resolutions'], list):
        return 'SHAPE'
    for group in ('entries', 'resolutions'):
        ids = []
        for e in value[group]:
            if not isinstance(e, dict) or not nonempty(e.get('id')):
                return 'SHAPE'
            ids.append(e['id'])
            if group == 'entries':
                if set(e) != {'id', 'targets', 'missing', 'class', 'reason', 'continuation'}:
                    return 'SHAPE'
                ts = e['targets']
                if (not isinstance(ts, list) or not ts or not all(target(t) for t in ts)
                        or len(set(ts)) != len(ts) or not isinstance(e['class'], str) or e['class'] not in CLASSES
                        or not nonempty(e['reason'])
                        or (e['continuation'] is not None and not nonempty(e['continuation']))):
                    return 'SHAPE'
                m = e['missing']
                if not isinstance(m, dict):
                    return 'SHAPE'
                if set(m) == {'record'}:
                    if not nonempty(m['record']):
                        return 'SHAPE'
                elif set(m) == {'expected'}:
                    a = m['expected']
                    if (not isinstance(a, dict) or set(a) != {'anchor', 'locator', 'digest'}
                            or not nonempty(a['anchor']) or not nonempty(a['locator'])
                            or (a['digest'] is not None and not nonempty(a['digest']))):
                        return 'SHAPE'
                else:
                    return 'SHAPE'
            else:
                keys = {'id', 'gap', 'target', 'action', 'evidence', 'reason', 'replaces'}
                if e.get('action') == 'RECLASSIFY':
                    keys.add('class')
                if (set(e) != keys or not isinstance(e['action'], str) or e['action'] not in {'RECOVERED', 'NOT_APPLICABLE', 'RECLASSIFY'}
                        or (e['action'] == 'RECLASSIFY' and (not isinstance(e['class'], str) or e['class'] not in CLASSES))
                        or not nonempty(e['gap']) or not target(e['target'])
                        or not unique_strings(e['evidence'], True) or not nonempty(e['reason'])
                        or not unique_strings(e['replaces'])):
                    return 'SHAPE'
        if len(set(ids)) != len(ids):
            return 'SHAPE'
    return 'TYPED'


def result_status(value, system='/4', triggered=True, reading='proposed'):
    """SD-261 result-only check on a new result. INCOMPLETE refuses every passing judgment and
    principal decision in its request (Manual 8.3 step 7); request_outcome below models only that refusal.
    `triggered` is the existing null_envelope duty, which only C75 B (not chosen) consults."""
    if system != '/4':
        # Old records are read as recorded: an old absent slot is unanswered/unknown.
        return 'INCOMPLETE' if reading == 'retroactive_incomplete' and value is None else 'READ_AS_RECORDED'
    shape = slot_shape(value)
    if shape == 'SHAPE':
        return 'SCHEMA_REFUSAL'
    if shape == 'UNANSWERED':
        if reading == 'all_slots_narrative' and isinstance(value, dict):
            # Wrong reading: catalogue 13.5's general alternatives (NONE with an enumerated reason, or a
            # narrative reference) applied to this slot, which the A14 catalogue exception withdraws.
            return 'CONFORMANT'
        return 'NOT_REQUIRED' if reading == 'c75_b_trigger_only' and not triggered else 'INCOMPLETE'
    return 'CONFORMANT'


def request_outcome(value, passing=('REVIEW_PASS',), reading='proposed'):
    """A new /4 result co-submitted with passing judgments or principal decisions (symbolic names).
    Manual 13.5 (A14): a required unanswered slot makes the result non-clean, and 8.3 step 7 refuses every
    passing judgment and principal decision in the request. Only this check is modelled: 'not refused'
    means not refused by it, never admitted; every other admission condition still applies."""
    status = result_status(value, reading=reading)
    if status == 'INCOMPLETE':
        return status, tuple((p, 'REFUSED') for p in passing)
    return status, tuple((p, 'NOT_REFUSED_BY_THIS_CHECK') for p in passing)


@dataclass(frozen=True)
class Gap:
    key: str
    target: Target
    classification: str = 'BLOCKER'
    position: int = 1
    admitted: bool = True
    current: bool = True
    acting: bool = True
    descriptor: str = 'expected-artifact'


@dataclass(frozen=True)
class Resolution:
    key: str
    gap: str
    target: Target
    action: str = 'RECOVERED'
    classification: str = ''
    position: int = 2
    replaces: tuple[str, ...] = ()
    admitted: bool = True
    current: bool = True
    acting: bool = True
    independent: bool = True
    independent_of_asserter: bool = True
    qualified: bool = True
    review_value: str = 'T'
    review_target: Target | None = None  # None abbreviates its own target, not missing binding
    evidence_available: bool = True
    review_same_task: bool = True
    route_available: bool = True
    review_kind: str = 'SUBJECT_TRIPLE'
    authority: str = 'REVIEW'  # or 'HUMAN': SD-262's human route
    human_authenticated: bool = True
    owner_authorized: bool = True
    human_answer: bool = True
    exact_attention: bool = True
    typed_content: bool = True
    separate_gate_request: bool = True
    before_gate: bool = True
    stakeholder_policy: ClearancePolicy | None = None
    human_actor: str = 'human:owner'
    gate_holder: bool = False  # independent fixture capacity; confers no clearance permission
    target_domain: str = 'D3'
    authenticated_humans: frozenset[str] = frozenset({'human:owner', 'human:stakeholder', 'human:holder'})


def resolution_valid(r, gap, all_resolutions):
    if (r.gap != gap.key or r.position <= gap.position or not r.admitted
            or r.action not in {'RECOVERED', 'NOT_APPLICABLE', 'RECLASSIFY'}
            or (r.action == 'RECLASSIFY' and r.classification not in CLASSES)):
        return False
    by_id = {v.key: v for v in all_resolutions}
    return all(k in by_id and by_id[k].position < r.position and by_id[k].gap == r.gap
               and by_id[k].target == r.target for k in r.replaces)


def effective(r, reading):
    if r.authority == 'HUMAN':
        # SD-262 human route: existing HUMAN_ATTENTION / HUMAN_DECISION ANSWER route.
        # Auth, target binding and currentness remain fixture facts, not qualifications.
        # 'review_only_a' is C76 A without C, not chosen.
        permitted = (r.owner_authorized if r.stakeholder_policy is None else
                     clearance_permission(r.stakeholder_policy, r.human_actor, r.target_domain,
                                          r.authenticated_humans, reading, gate_holder=r.gate_holder))
        owner_exception = (reading == 'stakeholder_owner_exception' and r.stakeholder_policy is not None
                           and r.human_actor == r.stakeholder_policy.owner)
        return (reading != 'review_only_a' and r.human_authenticated and permitted
                and r.human_answer and r.exact_attention and r.typed_content
                and r.separate_gate_request and r.before_gate and r.route_available
                and r.current and r.acting and r.qualified and r.evidence_available
                and (owner_exception or (r.independent and r.independent_of_asserter)))
    if r.authority != 'REVIEW':
        return False
    if reading == 'self_relief':  # C76 B (not chosen) and any self/asserter relief
        independent = True
    else:
        independent = r.independent and r.independent_of_asserter
    return (r.route_available and r.current and (r.acting or reading == 'foreign_frame') and independent
            and r.qualified and (r.review_value == 'T' or reading == 'provisional_relief')
            and r.review_same_task and r.review_kind == 'SUBJECT_TRIPLE'
            and (r.review_target is None or r.review_target == r.target)
            and r.evidence_available)


def roots(gaps, resolutions, asked, reading='proposed', lineage=REVISION_PREDECESSORS):
    """Return stable current disclosure rows and unresolved applicability/conflict bit."""
    rows, unknown = [], False
    # Same identity repeated is one root; same artifact under different identities is not.
    for g in sorted({g.key: g for g in gaps if g.admitted}.values(), key=lambda g: g.key):
        direct = g.target == asked
        # lineage holds pre-resolved earlier-target pairs and directed reidentifications.
        carry = (g.target, asked) in lineage or (g.target[0], asked[0]) in lineage
        if reading == 'backward_carry':
            carry = carry or g.target[0] == asked[0]
        if not direct and not carry:
            continue
        if reading == 'current_sources_only' and not (g.current and g.acting):
            continue
        rs = [r for r in resolutions if resolution_valid(r, g, resolutions)
              and (r.target == asked or reading == 'cross_target_relief') and effective(r, reading)]
        suppressors = rs
        if reading == 'ineffective_suppresses':
            suppressors = [r for r in resolutions if resolution_valid(r, g, resolutions) and r.target == asked]
        removed = {k for r in suppressors for k in r.replaces}
        tips = [r for r in rs if r.key not in removed]
        if reading == 'latest_wins' and tips:
            tips = [max(tips, key=lambda r: r.position)]
        values = {(r.action, r.classification) for r in tips}
        if len(values) > 1:
            unknown = unknown or reading != 'benign_conflict_ignored' or g.classification in EXCLUDING
            rows.append((g.key, g.classification if direct else 'REVIEW_REQUIRED', 'CONFLICT'))
        elif tips:
            r = tips[0]
            value = r.classification if r.action == 'RECLASSIFY' else 'RESOLVED'
            rows.append((g.key, value, r.action))
        elif direct:
            rows.append((g.key, g.classification, 'OPEN'))
        else:
            unknown = True
            rows.append((g.key, 'REVIEW_REQUIRED', 'CARRY'))
    return tuple(rows), unknown


def population(initial, edges):
    """Finite typed source graph, with identity dependencies included; cycles visit once."""
    seen, todo = set(), list(initial)
    while todo:
        node = todo.pop()
        if node in seen:
            continue
        seen.add(node)
        todo.extend(edges.get(node, ()))
    return frozenset(seen)


@dataclass(frozen=True)
class Source:
    key: str
    position: int
    request: str = ''
    task: str = ''


@dataclass(frozen=True)
class Witness:
    key: str = 'w'
    examined: frozenset[str] = frozenset()
    state: str = 'COMPLETE'
    current: bool = True
    acting: bool = True
    conformant: bool = True
    target: Target = ('s', 'scope', 'r1')
    kind: str = 'REVIEW'
    request: str = 'w-request'
    task: str = 'w-task'
    position: int = 10
    sources: tuple[Source, ...] | None = None
    # None abbreviates already-qualified strictly-earlier examined references.
    # Explicit Source fixtures exercise position and same-request/task membership.


def covered(required, witnesses, asked, reading='proposed'):
    if reading == 'unknown_is_empty':
        return True
    eligible = [w for w in witnesses if w.state == 'COMPLETE' and w.current and w.acting
                and w.conformant and w.target == asked and w.kind in WITNESS_KINDS
                and (w.sources is None or all(any(s.key == k and s.position < w.position
                        and s.request != w.request for s in w.sources) for k in w.examined))]
    examined = set().union(*(w.examined for w in eligible))
    exempt = {w.key for w in eligible}
    if reading != 'result_only_exemption':
        exempt.update(s.key for w in eligible for s in (w.sources or ())
                      if (w.request and s.request == w.request) or (w.task and s.task == w.task))
    # Whole eligible request/task is exempt from examination, never from gap projection.
    return bool(eligible) and set(required) - exempt <= examined


@dataclass(frozen=True)
class Gate:
    target: Target = ('s', 'scope', 'r1')
    outcome: str = 'ACCEPT'
    qualification: str = 'UNQUALIFIED'
    adequate: bool = True
    required_evidence: str = 'T'
    holder: bool = True
    exists: bool = True
    retained_core: bool = True
    same_core: bool = True
    revision_assessment: bool = True
    adverse: bool = False
    real_ledger: bool = False
    system: str = '/4'
    required: frozenset[str] = frozenset({'source'})
    witnesses: tuple[Witness, ...] = (Witness(examined=frozenset({'source'})),)
    lineage: tuple = REVISION_PREDECESSORS
    unavailable_sources: frozenset[str] = frozenset()
    signed_projection: tuple | None = None


def gate_view(gate, gaps=(), resolutions=(), reading='proposed'):
    rows, unknown = roots(gaps, resolutions, gate.target, reading, gate.lineage)
    coverage = covered(gate.required, gate.witnesses, gate.target, reading) and not unknown and not gate.unavailable_sources
    projection = (gate.target, tuple(sorted(gate.required)), rows, coverage, gate.required_evidence)
    if gate.real_ledger and reading != 'open_f1':
        return 'F1', rows, coverage
    if gate.system != '/4':
        return 'EARLIER_SYSTEM_UNCHANGED', rows, coverage
    if (not (gate.exists and gate.holder and gate.retained_core and gate.same_core)
            or (gate.signed_projection is not None and gate.signed_projection != projection)):
        return 'OWN_CHECK', rows, coverage
    if gate.outcome == 'REJECT':
        return 'VALID_REJECT', rows, coverage
    if not gate.adequate:
        return 'INADEQUATE', rows, coverage
    if not gate.revision_assessment:
        return 'REVISION_ASSESSMENT', rows, coverage
    if gate.qualification == 'UNQUALIFIED':
        excluding = CLASSES if reading == 'all_classes_exclude' else EXCLUDING
        if gate.required_evidence != 'T' and reading != 'gap_overrides_evidence':
            return 'REQUIRED_EVIDENCE', rows, coverage
        if any(c in excluding for _, c, _ in rows):
            return 'MISSING_RECORD', rows, coverage
        if not coverage and reading != 'c75_b_trigger_only':  # C75 B (not chosen): shown, no refusal
            return 'COVERAGE_UNKNOWN', rows, coverage
    if gate.adverse:
        return 'VETO_NO_DISCHARGE', rows, coverage
    if gate.qualification == 'QUALIFIED':
        return ('DISCHARGED' if reading == 'qualified_discharges' else 'P_NO_DISCHARGE'), rows, coverage
    return 'ELIGIBLE', rows, coverage  # not an assertion of product/gate adequacy


def showing(gate, gaps=(), resolutions=()):
    """Actual model projection retained for comparison, not a stand-in production core."""
    _, rows, coverage = gate_view(gate, gaps, resolutions)
    return (gate.target, tuple(sorted(gate.required)), rows, coverage, gate.required_evidence)
