"""Proposed batch-13 oracles, written from draft before execution, never production expectations.

All cases remain proposed. Wrong readings are local semantic counterexamples, not
benchmarks or production mutants. No random selection, held-out data or real ledger.
"""
from copy import deepcopy
from dataclasses import replace
from cases_s5_1 import S5Case
from missing_records_gl import (Gap, Resolution, Gate, Witness, slot_shape, roots,
                                gate_view, covered, population, showing)

CASES = []


def case(name, why, expected, fn, *refutes):
    CASES.append(S5Case('mr_' + name, why, expected,
                        {r: lambda r=r: fn(r) for r in ('proposed', *refutes)},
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
     lambda r: gate_view(replace(Gate(), witnesses=()), reading=r)[0], 'unknown_is_empty')
case('empty_does_not_clear_gap', 'New empty result preserves old root', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), reading=r)[0])
case('new_outside_report', 'Non-TASK_RESULT source added after witness makes coverage incomplete', 'COVERAGE_UNKNOWN',
     lambda r: gate_view(replace(Gate(), required=frozenset({'source', 'human-report'})), reading=r)[0],
     'unknown_is_empty')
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
case('lost_reconciliation_restores_gap', 'After loss/revocation, a non-current successor suppresses nothing', 'MISSING_RECORD',
     lambda r: gate_view(Gate(), (G,), (HIGH, replace(R, key='reconcile', position=4, replaces=(HIGH.key,),
                                                                  current=False)), r)[0])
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
