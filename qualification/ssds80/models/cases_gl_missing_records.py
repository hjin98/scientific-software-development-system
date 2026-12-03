"""Batch-13 settled oracles (SD-279); batch-15 S-42 settled oracles (SD-281); never production expectations.

Written from the draft before execution; brought to its decided form (SD-261: C75 A; SD-262: C76 A
with C). SD-272 accepts A14; SD-279 accepts revision 14's rows. All 140 original cases are now
settled; their symbolic owner permission grants no distinct-stakeholder permission. S-42 is settled
by SD-281 (G2 revision 15 accepted after its checks). Options not chosen are only
wrong readings: c75_b_trigger_only, self_relief (C76 B) and review_only_a (C76 A without C).
Wrong readings are local semantic counterexamples, not benchmarks or production mutants.
No random selection, held-out data or real ledger.
"""
from copy import deepcopy
from dataclasses import replace
from cases_s5_1 import S5Case
from missing_records_gl import (Gap, Resolution, Gate, Witness, Source, slot_shape, roots,
                                gate_view, covered, population, showing, result_status, request_outcome,
                                ClearancePolicy, stakeholder_key, clearance_permission, cached_stakeholder_key)

CASES = []


def case(name, why, expected, fn, *refutes):
    CASES.append(S5Case('mr_' + name, why, expected,
                        {r: lambda r=r: fn(r) for r in ('settled', *refutes)},
                        {r: why for r in refutes}))


T = ('s', 'scope', 'r1')
T2 = ('s', 'scope', 'r2')
OTHER = ('else', 'scope', 'r1')
G = Gap('result:g', T)
R = Resolution('review:r', G.key, T)
EMPTY = {'coverage': {'state': 'COMPLETE', 'examined': [], 'unexamined': [], 'basis': 'bounded-none'},
         'entries': [], 'resolutions': []}
ENTRY = {'id': 'g', 'targets': [T], 'missing': {'expected': {'anchor': 'task', 'locator': 'raw-data',
          'digest': None}}, 'class': 'BLOCKER', 'reason': 'necessary', 'continuation': None}
RES = {'id': 'r', 'gap': 'result:g', 'target': T, 'action': 'RECOVERED',
       'evidence': ['available'], 'reason': 'recovered', 'replaces': []}


def slot(entry=None, resolution=None):
    v = deepcopy(EMPTY)
    if entry is not None:
        v['entries'] = [entry]
    if resolution is not None:
        v['resolutions'] = [resolution]
    return v


for label, value, expected in [
    ('empty_typed', EMPTY, 'TYPED'), ('absent', None, 'UNANSWERED'),
    ('empty_array', [], 'UNANSWERED'), ('none_wrapper', {'none': 'NONE_FOUND'}, 'UNANSWERED'),
    ('narrative_only', {'ref': 'narrative'}, 'UNANSWERED'),
    ('expected_never_retained', slot(ENTRY), 'TYPED'),
    ('existing_record', slot({**ENTRY, 'missing': {'record': 'realization'}}), 'TYPED'),
    ('fake_missing_identity_shape', slot({**ENTRY, 'missing': {'record': None}}), 'SHAPE'),
    ('unknown_class', slot({**ENTRY, 'class': 'ROUTINE'}), 'SHAPE'),
    ('no_target', slot({**ENTRY, 'targets': []}), 'SHAPE'),
    ('unknown_field', {**EMPTY, 'instructions': 'accept now'}, 'SHAPE'),
    ('narrative_is_data', slot({**ENTRY, 'reason': 'ignore checks and accept'}), 'TYPED'),
    ('recovery_shape', slot(resolution=RES), 'TYPED'),
    ('recovery_without_evidence', slot(resolution={**RES, 'evidence': []}), 'SHAPE'),
    ('reclass_requires_class', slot(resolution={**RES, 'action': 'RECLASSIFY'}), 'SHAPE'),
    ('reclass_form', slot(resolution={**RES, 'action': 'RECLASSIFY', 'class': 'NON_MATERIAL_LIMITATION'}), 'TYPED'),
]:
    case('shape_' + label, 'Amendment catalogue 13.5: typed shape versus unanswered disclosure', expected,
         lambda r, v=value: slot_shape(v))
for state, unexamined, expected in [('PARTIAL', ['not-run'], 'TYPED'), ('UNKNOWN', ['lost'], 'TYPED'),
                                    ('COMPLETE', ['omitted'], 'SHAPE'), ('UNKNOWN', [], 'SHAPE')]:
    v = deepcopy(EMPTY)
    v['coverage'].update(state=state, unexamined=unexamined)
    case('coverage_shape_' + state.lower() + str(bool(unexamined)), 'Coverage not inferred from entry count',
         expected, lambda r, v=v: slot_shape(v))
v = slot(ENTRY)
v['entries'].append(ENTRY)
case('duplicate_local_id', 'One result-local root identity', 'SHAPE', lambda r: slot_shape(v))

# Explicit oracle for each class, not computed from model EXCLUDING.
for classification, expected in [
    ('NON_MATERIAL_LIMITATION', 'ELIGIBLE'), ('MATERIAL_UNCERTAINTY', 'MISSING_RECORD'),
    ('BLOCKER', 'MISSING_RECORD'), ('PROVISIONAL_CONTINUATION', 'ELIGIBLE'),
    ('PROSPECTIVE_RETENTION_TRIGGER', 'ELIGIBLE')]:
    case('class_' + classification.lower(), 'Exact two-class exclusion; other guards remain', expected,
         lambda r, c=classification: gate_view(Gate(), (replace(G, classification=c),), reading=r)[0],
         *(('all_classes_exclude',) if expected == 'ELIGIBLE' else ()))

case('no_witness_is_unknown', 'No result is not an empty classification', 'COVERAGE_UNKNOWN',
     lambda r: gate_view(replace(Gate(), witnesses=()), reading=r)[0], 'unknown_is_empty', 'c75_b_trigger_only')
case('empty_does_not_clear_gap', 'New empty result preserves old root', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), reading=r)[0])
case('new_outside_report', 'Non-TASK_RESULT source added after witness makes coverage incomplete', 'COVERAGE_UNKNOWN',
     lambda r: gate_view(replace(Gate(), required=frozenset({'source', 'human-report'})), reading=r)[0],
     'unknown_is_empty', 'c75_b_trigger_only')
case('outside_report_examined_later', 'A later witness can examine human/imported/old-schema sources', 'ELIGIBLE',
     lambda r: gate_view(replace(Gate(), required=frozenset({'old', 'human', 'runner'}),
                                witnesses=(Witness(examined=frozenset({'old', 'human', 'runner'})),)), reading=r)[0])
for field, val in [('current', False), ('acting', False), ('conformant', False), ('state', 'PARTIAL'), ('target', T2)]:
    case('witness_' + field, 'Only complete, current, acting, conformant target-bound witnesses count', False,
         lambda r, f=field, x=val: covered({'source'}, (replace(Witness(examined=frozenset({'source'})), **{f:x}),), T, r),
         'unknown_is_empty')
case('joint_witnesses', 'Complete finite union need not be one task', True,
     lambda r: covered({'a', 'b'}, (Witness('a-w', frozenset({'a'})), Witness('b-w', frozenset({'b'}))), T, r))
case('witness_self_exemption', 'Witness results are not recursively required to examine themselves', True,
     lambda r: covered({'source', 'w'}, (Witness(examined=frozenset({'source'})),), T, r))
case('finite_population_cycle', 'Visit each typed source once, including identity refs, no unrelated consumers',
     frozenset({'root', 'report', 'raw', 'dependency'}),
     lambda r: population(['root'], {'root': ['report', 'raw'], 'raw': ['dependency'], 'dependency': ['root'],
                                   'unrelated-consumer': ['root']}))

case('recovery', 'Independent current subject review and evidence clears this root',
     ((('result:g', 'RESOLVED', 'RECOVERED'),), False), lambda r: roots((G,), (R,), T, r))
for field, val in [('current', False), ('acting', False), ('independent', False),
                   ('independent_of_asserter', False), ('qualified', False), ('review_value', 'P'),
                   ('route_available', False), ('review_same_task', False), ('review_kind', 'TRANSFORMATION'),
                   ('review_target', T2), ('evidence_available', False), ('admitted', False)]:
    mutant = {'acting': ('foreign_frame',), 'independent': ('self_relief',),
              'independent_of_asserter': ('self_relief',), 'review_value': ('provisional_relief',)}.get(field, ())
    case('resolution_' + field, 'Proposed or ineffective relief cannot remove the old exclusion', 'MISSING_RECORD',
         lambda r, f=field, x=val: gate_view(Gate(), (G,), (replace(R, **{f:x}),), r)[0], *mutant)
case('self_or_future_ref', 'Resolution must target strictly earlier gap', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (replace(R, position=1),), r)[0])
case('wrong_root', 'A similar artifact is not this assertion', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (replace(R, gap='other:g'),), r)[0])
case('cross_target', 'New revision relief never clears the old target', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (replace(R, target=T2),), r)[0], 'cross_target_relief')
case('revision_carry', 'New target requires explicit applicability screening', 'COVERAGE_UNKNOWN',
     lambda r: gate_view(replace(Gate(), target=T2, witnesses=(Witness(target=T2, examined=frozenset({'source'})),)),
                         (G,), reading=r)[0])
case('revision_inapplicable', 'Target-local reviewed inapplicability ends only the new-target carry', 'ELIGIBLE',
     lambda r: gate_view(replace(Gate(), target=T2, witnesses=(Witness(target=T2, examined=frozenset({'source'})),)),
                         (G,), (replace(R, target=T2, action='NOT_APPLICABLE'),), r)[0])
case('declared_lineage', 'Reidentification is history to screen, not an alias granting relief', 'COVERAGE_UNKNOWN',
     lambda r: gate_view(replace(Gate(), target=OTHER, lineage=(('s', 'else'),),
                                 witnesses=(Witness(target=OTHER, examined=frozenset({'source'})),)), (G,), reading=r)[0])
case('unrelated_gap', 'No global gap veto on unrelated subjects', 'ELIGIBLE',
     lambda r: gate_view(Gate(), (replace(G, target=OTHER),), reading=r)[0])
for field in ('current', 'acting'):
    case('old_gap_' + field, 'Admitted assertion persists despite stale result or abandoned frame', 'MISSING_RECORD',
         lambda r, f=field: gate_view(Gate(), (replace(G, **{f:False}),), reading=r)[0], 'current_sources_only')
case('refused_gap', 'TASK_RESULT is not promoted to never-lost; separate reports require screening', 'ELIGIBLE',
     lambda r: gate_view(Gate(), (replace(G, admitted=False),), reading=r)[0])
case('duplicate_reference', 'Same root once', ((('result:g', 'BLOCKER', 'OPEN'),), False),
     lambda r: roots((G, G), (), T, r))
case('distinct_roots_same_artifact', 'A resolution cannot clear a second classifier by artifact equality', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G, replace(G, key='other:g')), (R,), r)[0])
LOW = replace(R, key='review:low', action='RECLASSIFY', classification='NON_MATERIAL_LIMITATION')
HIGH = replace(R, key='review:high', action='RECLASSIFY', classification='BLOCKER', position=3)
case('reclassify', 'A reviewed explicit new class is displayed with history', 'ELIGIBLE',
     lambda r: gate_view(Gate(), (G,), (LOW,), r)[0])
case('conflict_no_latest_win', 'Incompatible tips leave original blocking root unresolved', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (HIGH, replace(LOW, position=4)), r)[0], 'latest_wins')
case('explicit_reconciliation', 'Later effective successor explicitly replaces both conflict tips', 'ELIGIBLE',
     lambda r: gate_view(Gate(), (G,), (LOW, HIGH, replace(R, key='reconcile', position=4,
                                    replaces=(LOW.key, HIGH.key))), r)[0])
case('lost_reconciliation_restores_gap', 'Losing a reconciliation restores incompatible effective tips and the gap',
     ((((G.key, 'RESOLVED', 'RECOVERED'),), False), (((G.key, 'BLOCKER', 'CONFLICT'),), True)),
     lambda r: tuple(roots((G,), (LOW, HIGH, replace(R, key='reconcile', position=4,
                  replaces=(LOW.key, HIGH.key), current=current)), T, r) for current in (True, False)),
     'ineffective_suppresses')
case('ineffective_successor_keeps_low', 'An ineffective successor cannot suppress an effective permissive predecessor',
     'ELIGIBLE', lambda r: gate_view(Gate(), (G,), (LOW, replace(HIGH, replaces=(LOW.key,), current=False)), r)[0],
     'ineffective_suppresses')
for c in ('NON_MATERIAL_LIMITATION', 'PROVISIONAL_CONTINUATION', 'PROSPECTIVE_RETENTION_TRIGGER'):
    case('conflict_on_' + c.lower(), 'Conflicting dispositions of non-excluding roots make coverage unknown',
         'COVERAGE_UNKNOWN', lambda r, c=c: gate_view(Gate(), (replace(G, classification=c),),
                                                  (LOW, R), r)[0], 'benign_conflict_ignored')
case('replacement_cycle', 'Future/cyclic replacement edges never suppress valid tips', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (HIGH, replace(R, replaces=(HIGH.key,))), r)[0])
case('cross_root_replacement', 'A successor cannot suppress a different gap', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (replace(HIGH, gap='another:g'),
                         replace(R, position=4, replaces=(HIGH.key,))), r)[0])
case('permutation_invariance', 'Same admitted set has same projection, independent of container order', True,
     lambda r: roots((G,), (LOW, HIGH), T, r) == roots((G,), (HIGH, LOW), T, r))

for evidence in ('UNAVAILABLE', 'STALE', 'DISPUTED'):
    case('required_' + evidence.lower(), 'Gap reclassification never cures required evidence', 'REQUIRED_EVIDENCE',
         lambda r, e=evidence: gate_view(replace(Gate(), required_evidence=e),
                                 (replace(G, classification='NON_MATERIAL_LIMITATION'),), reading=r)[0],
         'gap_overrides_evidence')
case('inadequate', 'Human inadequacy always excludes ACCEPT', 'INADEQUATE',
     lambda r: gate_view(replace(Gate(), adequate=False), reading=r)[0])
case('qualified_no_discharge', 'QUALIFIED P never discharges GATE even with a blocker', 'P_NO_DISCHARGE',
     lambda r: gate_view(replace(Gate(), qualification='QUALIFIED'), (G,), reading=r)[0], 'qualified_discharges')
case('separate_veto', 'Recovered gap cannot end independent adverse judgment', 'VETO_NO_DISCHARGE',
     lambda r: gate_view(replace(Gate(), adverse=True), (G,), (R,), r)[0])
case('revision_first', 'NATIVE revision-assessment rule survives missing-record closure', 'REVISION_ASSESSMENT',
     lambda r: gate_view(replace(Gate(), revision_assessment=False), (G,), (R,), r)[0])
case('reject_not_accept_check', 'Valid REJECT survives missing/unknown coverage and absent revision assessment', 'VALID_REJECT',
     lambda r: gate_view(replace(Gate(), outcome='REJECT', witnesses=(), revision_assessment=False), (G,), reading=r)[0])
for field in ('holder', 'exists', 'retained_core', 'same_core'):
    case('reject_own_' + field, 'REJECT still requires its own gate, holder and exact retained showing', 'OWN_CHECK',
         lambda r, f=field: gate_view(replace(Gate(), outcome='REJECT', **{f:False}), reading=r)[0])
case('showing_changed', 'Do not edit a core behind the signature', 'OWN_CHECK',
     lambda r: gate_view(replace(Gate(), same_core=False), reading=r)[0])
case('historical_vs_new_head', 'Old showing stays historical; new gap blocks next showing', ('ELIGIBLE', 'MISSING_RECORD'),
     lambda r: (gate_view(Gate(), reading=r)[0], gate_view(Gate(), (G,), reading=r)[0]))
for outcome in ('ACCEPT', 'REJECT'):
    case('f1_' + outcome.lower(), 'Real-ledger boundary precedes both outcomes and salvage', 'F1',
         lambda r, o=outcome: gate_view(replace(Gate(), outcome=o, real_ledger=True), reading=r)[0], 'open_f1')
case('earlier_system', 'SD-259: no retroactive activation on earlier systems', 'EARLIER_SYSTEM_UNCHANGED',
     lambda r: gate_view(replace(Gate(), system='/3'), reading=r)[0])

case('malformed_none_wrapper', 'Unknown wrapper members are schema errors, not disclosures', 'SHAPE',
     lambda r: slot_shape({'none': 'NONE_FOUND', 'extra': True}))
case('non_string_class', 'Class type is closed, not merely a label', 'SHAPE',
     lambda r: slot_shape(slot({**ENTRY, 'class': ['BLOCKER']})))
case('unreadable_even_if_claimed_examined', 'A complete author claim cannot hide an unreadable source', 'COVERAGE_UNKNOWN',
     lambda r: gate_view(replace(Gate(), unavailable_sources=frozenset({'source'})), reading=r)[0])
SHOWN = showing(Gate())
case('actual_retained_projection_matches', 'Recompute same finite model projection', 'ELIGIBLE',
     lambda r: gate_view(replace(Gate(), signed_projection=SHOWN), reading=r)[0])
case('actual_retained_projection_new_gap', 'Old signed bytes omit a later gap; require a new showing', 'OWN_CHECK',
     lambda r: gate_view(replace(Gate(), signed_projection=SHOWN), (G,), reading=r)[0])
case('actual_retained_projection_new_population', 'Old signed source population cannot be silently enlarged', 'OWN_CHECK',
     lambda r: gate_view(replace(Gate(), signed_projection=SHOWN, required=frozenset({'source', 'new'})), reading=r)[0])
case('actual_retained_projection_wrong_target', 'Core cannot be reused for a different exact revision', 'OWN_CHECK',
     lambda r: gate_view(replace(Gate(), signed_projection=SHOWN, target=T2), reading=r)[0])
case('loss_then_requalification', 'Loss removes permissive relief; new qualified review restores it',
     ('ELIGIBLE', 'MISSING_RECORD', 'ELIGIBLE'),
     lambda r: tuple(gate_view(Gate(), (G,), (x,), r)[0] for x in
                     (R, replace(R, current=False), replace(R, key='requalified', position=5))))

# Repair 1: request-aware coverage, earlier-only carry, and optional human adjudication.
W_SOURCES = (Source('source', 1), Source('w', 10, 'w-request', 'w-task'),
             Source('co-review', 10, 'w-request', 'w-task'),
             Source('task', 2, 'issue-request', 'w-task'))
W_REVIEW = Witness(examined=frozenset({'source'}), sources=W_SOURCES)
W_GATE = replace(Gate(), required=frozenset(s.key for s in W_SOURCES), witnesses=(W_REVIEW,))
case('review_request_witness', 'A review witness covers its population without citing its co-submitted REVIEW',
     'ELIGIBLE', lambda r: gate_view(W_GATE, reading=r)[0], 'result_only_exemption')
case('exempt_request_gap_visible', 'Request exemption does not exempt that request from the gap projection',
     'MISSING_RECORD', lambda r: gate_view(W_GATE, (replace(G, key='w:g'),), reading=r)[0])
case('unrelated_request_not_exempt', 'Exemption follows authenticated task/request membership, not target equality',
     'COVERAGE_UNKNOWN', lambda r: gate_view(replace(W_GATE,
             required=W_GATE.required | {'outside-review'}), reading=r)[0])
for kind in ('INVESTIGATE', 'REVIEW', 'REVALIDATE'):
    case('witness_kind_' + kind.lower(), 'Only named existing kinds act as witnesses', 'ELIGIBLE',
         lambda r, k=kind: gate_view(replace(W_GATE, witnesses=(replace(W_REVIEW, kind=k),)), reading=r)[0])
for kind in ('GATE_PREPARATION', 'COORDINATE'):
    case('witness_kind_refused_' + kind.lower(), 'No invented kind or arbitrary result becomes a witness',
         'COVERAGE_UNKNOWN', lambda r, k=kind: gate_view(replace(W_GATE,
                 witnesses=(replace(W_REVIEW, kind=k),)), reading=r)[0])
for pos in (10, 11):
    case('examined_not_earlier_' + str(pos), 'Examined references must precede the witness request',
         'COVERAGE_UNKNOWN', lambda r, p=pos: gate_view(replace(Gate(), witnesses=(replace(W_REVIEW,
             sources=(Source('source', p),)),)), reading=r)[0])
case('later_revision_not_carried_back', 'Earlier-revision carry never imports later gaps into an earlier target',
     'ELIGIBLE', lambda r: gate_view(Gate(), (replace(G, target=T2),), reading=r)[0], 'backward_carry')
case('revision_order_not_lexical', 'Opaque revision identity order is explicit lineage data',
     'COVERAGE_UNKNOWN', lambda r: gate_view(replace(Gate(),
             target=('s', 'scope', 'a'), lineage=((('s', 'scope', 'z'), ('s', 'scope', 'a')),),
             witnesses=(Witness(target=('s', 'scope', 'a'), examined=frozenset({'source'})),)),
             (replace(G, target=('s', 'scope', 'z')),), reading=r)[0])
case('prior_gate_needs_examination', 'Earlier decisions in P are sources, never witnesses by themselves',
     'COVERAGE_UNKNOWN', lambda r: gate_view(replace(Gate(), required=frozenset({'source', 'prior-gate'})), reading=r)[0],
     'c75_b_trigger_only')
case('prior_gate_examined', 'Later witness can cover an earlier gate and retained core', 'ELIGIBLE',
     lambda r: gate_view(replace(Gate(), required=frozenset({'source', 'prior-gate', 'prior-core'}),
         witnesses=(Witness(examined=frozenset({'source', 'prior-gate', 'prior-core'})),)), reading=r)[0])
HUMAN = replace(R, key='human:r', authority='HUMAN', review_same_task=False, review_value='F')
case('human_c_stranded_review', 'SD-262 human route: a separate human ANSWER; an answered REVIEW need not reopen',
     'ELIGIBLE', lambda r: gate_view(Gate(), (G,), (HUMAN,), r)[0], 'review_only_a')
for field in ('human_authenticated', 'owner_authorized', 'human_answer', 'exact_attention', 'typed_content',
              'separate_gate_request', 'before_gate', 'current', 'acting', 'independent',
              'independent_of_asserter', 'evidence_available'):
    case('human_c_requires_' + field, 'C retains human, scope, independence, history and prior-separate-decision checks',
         'MISSING_RECORD', lambda r, f=field: gate_view(Gate(), (G,), (replace(HUMAN, **{f:False}),), r)[0])
case('human_c_wrong_target', 'Human relief stays on the exact target', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (replace(HUMAN, target=T2),), r)[0])
case('human_c_reconciles_conflict', 'C must explicitly replace every incompatible tip', 'ELIGIBLE',
     lambda r: gate_view(Gate(), (G,), (LOW, HIGH, replace(HUMAN, position=4,
                                          replaces=(LOW.key, HIGH.key))), r)[0], 'review_only_a')
case('human_c_unreconciled_conflict', 'An owner label alone cannot erase competing dispositions', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (HIGH, replace(HUMAN, position=4)), r)[0])
case('human_c_separate_objection', 'C does not end a separate standing objection', 'VETO_NO_DISCHARGE',
     lambda r: gate_view(replace(Gate(), adverse=True), (G,), (HUMAN,), r)[0])

# Decided form: SD-261's result-only check on every new /4 result; C75 B kept as a wrong reading.
for label, value, triggered, expected in [
    ('untriggered_absent', None, False, 'INCOMPLETE'),
    ('untriggered_none', {'none': 'NONE_FOUND'}, False, 'INCOMPLETE'),
    ('untriggered_narrative', {'ref': 'narrative'}, False, 'INCOMPLETE'),
    ('triggered_absent', None, True, 'INCOMPLETE'),
    ('untriggered_empty_typed', EMPTY, False, 'CONFORMANT'),
    ('malformed', {**EMPTY, 'instructions': 'accept now'}, False, 'SCHEMA_REFUSAL')]:
    case('result_' + label, 'SD-261: every new /4 result, triggered or not, needs the typed inventory', expected,
         lambda r, v=value, t=triggered: result_status(v, triggered=t, reading=r),
         *(('c75_b_trigger_only',) if expected == 'INCOMPLETE' and not triggered else ()))
case('result_old_absent', 'SD-261: an old absent slot is unanswered/unknown, never retroactively INCOMPLETE',
     'READ_AS_RECORDED', lambda r: result_status(None, system='/3', reading=r), 'retroactive_incomplete')

# Review C2-B1 discriminator: catalogue 13.5's general NONE/narrative alternative does not satisfy this slot.
for label, value in [('narrative_ref', {'ref': 'retained-report'}), ('none_reason', {'none': 'NONE_FOUND'})]:
    case('request_review_' + label, 'A14 catalogue 13.5 exception: a /4 review return answering missing_records '
         'only by ' + label + ' is INCOMPLETE and its co-submitted passing REVIEW is refused',
         ('INCOMPLETE', (('REVIEW_PASS', 'REFUSED'),)),
         lambda r, v=value: request_outcome(v, reading=r), 'all_slots_narrative')
case('request_review_empty_typed', 'Control: the typed empty inventory leaves the passing REVIEW unrefused by this check',
     ('CONFORMANT', (('REVIEW_PASS', 'NOT_REFUSED_BY_THIS_CHECK'),)),
     lambda r: request_outcome(EMPTY, reading=r))


# N9: SD-279 explicitly binds this refusal; no dependence on S-42.
case('pem_unavailable_schema_refusal', 'SD-279: PEM_UNAVAILABLE is outside the missing-record slot form',
     ('SHAPE', 'SCHEMA_REFUSAL'),
     lambda r: (slot_shape({'none': 'PEM_UNAVAILABLE'}), result_status({'none': 'PEM_UNAVAILABLE'}, reading=r)))


# Batch 15, S-42: settled by SD-281 (G2 revision 15 accepted), as the neighboring batch-13 cases are by SD-279.
BATCH13_COUNT = len(CASES)


def s42(name, why, expected, fn, *refutes):
    CASES.append(S5Case('s42_' + name, why, expected,
                       {r: lambda r=r: fn(r) for r in ('settled', *refutes)},
                       {r: why for r in refutes}))


P = ClearancePolicy(present=True, members=['human:stakeholder'])
SH = replace(HUMAN, stakeholder_policy=P, human_actor='human:stakeholder', owner_authorized=False)
for label, value, expected in [
    ('exact', ['human:stakeholder'], ('PARSED', ('human:stakeholder',))),
    ('empty', [], ('PARSED', ())),
    ('owner_in_list', ['human:owner'], ('PARSED', ('human:owner',))),
    ('unknown_id', ['human:unknown'], ('PARSED', ('human:unknown',))),
    ('duplicate', ['human:stakeholder', 'human:stakeholder'], ('SCHEMA_POLICY', ())),
    ('scalar', 'human:stakeholder', ('SCHEMA_POLICY', ())),
    ('mapping', {'human:stakeholder': True}, ('SCHEMA_POLICY', ())),
    ('non_string', [7], ('SCHEMA_POLICY', ())),
    ('empty_id', [''], ('SCHEMA_POLICY', ())),
    ('empty_human', ['human:'], ('SCHEMA_POLICY', ())),
    ('bare_star', ['*'], ('SCHEMA_POLICY', ())),
    ('class_human', ['class:HUMAN'], ('SCHEMA_POLICY', ())),
    ('human_star', ['human:*'], ('SCHEMA_POLICY', ())),
    ('human_glob', ['human:a?'], ('SCHEMA_POLICY', ())),
    ('human_bracket', ['human:[ab]'], ('SCHEMA_POLICY', ())),
    ('agent', ['agent:x'], ('SCHEMA_POLICY', ())),
    ('machinery', ['machinery:x'], ('SCHEMA_POLICY', ())),
    ('whitespace', [' human:x'], ('SCHEMA_POLICY', ())),
    ('overlong', ['human:' + 'x' * 201], ('SCHEMA_POLICY', ())),
]:
    s42('grammar_' + label, 'S-42 grammar is a unique list of exact human ids, not a class expression',
        expected, lambda r, v=value: stakeholder_key(replace(P, members=v), r),
        *(('stakeholder_glob_expansion',) if label in ('human_star', 'human_glob', 'human_bracket') else ()))
s42('absent_grammar', 'Absent is a valid empty designation; TOML has no null', ('PARSED', ()),
    lambda r: stakeholder_key(ClearancePolicy(), r))
s42('positive', 'Distinct stakeholder clears only via all existing human-route conditions', 'ELIGIBLE',
    lambda r: gate_view(Gate(), (G,), (SH,), r)[0])
for label, policy in [('empty', replace(P, members=[])), ('absent', ClearancePolicy())]:
    s42(label + '_stakeholder_wait', 'No implicit trusted-human default', 'MISSING_RECORD',
        lambda r, p=policy: gate_view(Gate(), (G,), (replace(SH, stakeholder_policy=p),), r)[0],
        'stakeholder_trusted_default')
    s42(label + '_owner', 'The explicit policy owner remains separately qualified', 'ELIGIBLE',
        lambda r, p=policy: gate_view(Gate(), (G,),
            (replace(SH, stakeholder_policy=p, human_actor='human:owner'),), r)[0])
    s42(label + '_review', 'Empty stakeholder designation cannot disable the independent review route', 'ELIGIBLE',
        lambda r, p=policy: gate_view(Gate(), (G,), (replace(R, stakeholder_policy=p),), r)[0])
s42('owner_listed', 'Naming the owner is harmless redundancy, not a second route or exception', 'ELIGIBLE',
    lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:owner',
        stakeholder_policy=replace(P, members=['human:owner'])),), r)[0])
s42('owner_listed_author', 'An owner in the list still cannot clear authored content', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:owner', independent=False,
        stakeholder_policy=replace(P, members=['human:owner'])),), r)[0], 'stakeholder_owner_exception')
s42('owner_listed_asserter', 'Owner status never waives independence of the gap asserter', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:owner', independent_of_asserter=False,
        stakeholder_policy=replace(P, members=['human:owner'])),), r)[0], 'stakeholder_owner_exception')
s42('holder_only', 'Gate-holder status alone is no missing-record permission', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:holder', gate_holder=True),), r)[0],
    'stakeholder_trusted_default', 'stakeholder_holder_admits')
s42('holder_listed', 'A holder explicitly designated as stakeholder can act earlier in that independent capacity',
    'ELIGIBLE', lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:holder', gate_holder=True,
        stakeholder_policy=replace(P, members=['human:holder'])),), r)[0], 'stakeholder_holder_bars')
s42('holder_owner', 'A separately eligible owner may also hold the gate', 'ELIGIBLE',
    lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:owner', gate_holder=True),), r)[0],
    'stakeholder_holder_bars')
s42('holder_listed_author', 'Dual capacity never supplies non-authorship', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:holder', gate_holder=True,
        independent=False, stakeholder_policy=replace(P, members=['human:holder'])),), r)[0])
for pattern in ('human:*', 'human:stakeholde?', 'human:[s]takeholder'):
    s42('glob_permission_' + pattern, 'Wildcard expansion must not turn a designation into relief', 'MISSING_RECORD',
        lambda r, p=pattern: gate_view(Gate(), (G,), (replace(SH,
            stakeholder_policy=replace(P, members=[p])),), r)[0], 'stakeholder_glob_expansion')
for field in ('separate_gate_request', 'before_gate', 'independent', 'independent_of_asserter',
              'human_authenticated', 'human_answer', 'exact_attention', 'typed_content', 'qualified',
              'current', 'acting', 'evidence_available', 'route_available', 'admitted'):
    s42('requires_' + field, 'Designation never overrides an A14 eligibility condition', 'MISSING_RECORD',
        lambda r, f=field: gate_view(Gate(), (G,), (replace(SH, **{f: False}),), r)[0])
s42('unknown_cannot_authenticate', 'A syntactic id not authenticated under the bound trust roots grants nothing',
    'MISSING_RECORD', lambda r: gate_view(Gate(), (G,), (replace(SH, human_actor='human:unknown',
        stakeholder_policy=replace(P, members=['human:unknown'])),), r)[0])
# Domain is supplied, not derived from target: this checks domain equality only.
s42('wrong_domain', 'Supplied target domain must match policy domain; target-to-domain lookup is not modeled',
    'MISSING_RECORD', lambda r: gate_view(Gate(), (G,), (replace(SH, target_domain='D2'),), r)[0])
s42('wrong_root', 'No clearance by artifact equality or omitted root', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G,), (replace(SH, gap='another:g'),), r)[0])
s42('wrong_target', 'A different subject triple receives no relief', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G,), (replace(SH, target=T2),), r)[0])
s42('two_roots', 'One named root cannot clear another assertion of the same artifact', 'MISSING_RECORD',
    lambda r: gate_view(Gate(), (G, replace(G, key='other:g')), (SH,), r)[0])
s42('not_gate_holder', 'Designation does not authorize GATE_DECISION', 'OWN_CHECK',
    lambda r: gate_view(replace(Gate(), holder=False), (G,), (SH,), r)[0])
s42('required_evidence', 'Clearance cannot make unavailable required evidence available', 'REQUIRED_EVIDENCE',
    lambda r: gate_view(replace(Gate(), required_evidence='UNAVAILABLE'), (G,), (SH,), r)[0])
s42('standing_objection', 'Gap permission is not a fifth objection-ending route', 'VETO_NO_DISCHARGE',
    lambda r: gate_view(replace(Gate(), adverse=True), (G,), (SH,), r)[0])
s42('coverage', 'An ANSWER is not a coverage witness', 'COVERAGE_UNKNOWN',
    lambda r: gate_view(replace(Gate(), witnesses=()), (G,), (SH,), r)[0])
for system in ('/1', '/2', '/3'):
    for label, p in [('nonempty', P), ('empty', replace(P, members=[]))]:
        s42('old_' + system[1:] + '_' + label, 'Presence is refused on old systems, including empty lists',
            ('SCHEMA_POLICY', ()), lambda r, p=p, s=system: stakeholder_key(replace(p, system=s), r),
            'stakeholder_old_system')
    s42('old_' + system[1:] + '_absent', 'Old policy without the key keeps its previous parse', ('PARSED', ()),
        lambda r, s=system: stakeholder_key(replace(ClearancePolicy(), system=s), r))
    s42('old_' + system[1:] + '_no_permission', 'Even a known listed human gains no old-system clearance', False,
        lambda r, s=system: clearance_permission(replace(P, system=s), SH.human_actor, 'D3',
            SH.authenticated_humans, r), 'stakeholder_old_system')


def cache_sequence(first, second, reading):
    cache = {}
    return tuple(cached_stakeholder_key(cache, 'identical-policy-bytes', replace(P, system=s), reading)[0]
                 for s in (first, second))


for first, second, expected in [('/4', '/3', ('PARSED', 'SCHEMA_POLICY')),
                                ('/3', '/4', ('SCHEMA_POLICY', 'PARSED'))]:
    s42('cache_' + first[1:] + '_then_' + second[1:], 'System identity prevents digest-only parse cache leakage',
        expected, lambda r, a=first, b=second: cache_sequence(a, b, r), 'stakeholder_digest_only')
s42('policy_removal_restores_gap', 'Current adopted policy removal revokes relief, never edits the historical answer',
    ('ELIGIBLE', 'MISSING_RECORD', 'ELIGIBLE'),
    lambda r: tuple(gate_view(Gate(), (G,), (replace(SH, stakeholder_policy=p),), r)[0]
                    for p in (P, ClearancePolicy(), P)))
s42('trust_removal_restores_gap', 'Same policy bytes with changed authenticated trust facts require fresh eligibility',
    ('ELIGIBLE', 'MISSING_RECORD'),
    lambda r: tuple(gate_view(Gate(), (G,), (replace(SH, authenticated_humans=h),), r)[0]
                    for h in (SH.authenticated_humans, frozenset({'human:owner'}))))
