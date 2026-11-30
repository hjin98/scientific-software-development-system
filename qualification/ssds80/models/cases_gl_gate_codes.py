"""Batch 16 S-43, accepted by SD-284: every reference reading is settled (relabelled at plan revision 229).

Selection: deterministic boundary contrasts from slice-2 §§6/7 (A01/A02/A08-A12,
G04/G06/G10/G18), S-42 and F35. Expected values are literal design expectations,
not captured production output. Wrong readings are authored alternatives, not
production mutations or independent tests. Supplied facts retain the model limits.
"""
from dataclasses import replace
from cases_s5_1 import S5Case
from gate_codes_gl import Adoption, Gate, Root, ends_candidate, gate, history, members, policy

CASES = []


def case(name, why, expected, fn, value, *wrong):
    readings = ('settled',) + wrong
    CASES.append(S5Case(name, why, expected,
                        {r: (lambda r=r: fn(value, r)) for r in readings},
                        {r: why for r in wrong}))


DELTA = frozenset({'REF_GATE_SHOWING', 'OBLIGATION_GATE_EVIDENCE',
                   'OBLIGATION_GATE_MISSING_RECORDS', 'OBLIGATION_GATE_COVERAGE', 'SCHEMA_POLICY'})
case('schema2_five_explicit_members', 'CN1: freeze the explicit five-member delta now', DELTA,
     members, 2, 'defer_policy')
case('schema1_no_new_members', 'No silent extension of frozen schema 1', frozenset(),
     members, 1, 'extend_schema1')
case('unknown_schema_not_implied', 'Membership in 2 grants no membership in a future schema',
     frozenset(), members, 3)
for code in sorted(DELTA):
    case('nonmerit_' + code.lower(), 'Each new member is a wait/refusal, never a candidate ending',
         False, ends_candidate, (code,), 'gate_wait_is_merit')
    case('mixed_nonmerit_' + code.lower(), 'F35 requires all reasons to be merit reasons',
         False, ends_candidate, ('REGRESSION', code), 'gate_wait_is_merit')
case('merit_control', 'Existing merit-only control still ends candidate', True,
     ends_candidate, ('REGRESSION',))
case('empty_reasons', 'No refusal cannot count as merit rejection', False, ends_candidate, ())

base = Gate()
case('u_clear', 'Selected exclusions all clear; no admission/discharge claim', (), gate, base)
for q in ('QUALIFIED', 'UNQUALIFIED'):
    case('showing_drift_' + q.lower(), 'A11: both ACCEPT qualifications require fresh showing',
         ((2, 'REF_GATE_SHOWING', ('projection',)),), gate,
         replace(base, qualification=q, projection_changed=True), 'drift_is_predicate', 'ignore_showing')
case('unrelated_append', 'A11: head inequality alone is not material projection change', (), gate,
     replace(base, head_changed=True), 'latest_head')
case('same_prefix', 'Same semantic inputs at same prefix pass selected checks', (), gate, base)
case('forged_named_core', 'A10/A12: failed named-head reconstruction is REF_OBJECT, not showing drift',
     ((2, 'REF_OBJECT', ('core',)),), gate,
     replace(base, core_reconstructs=False, projection_changed=True))
case('missing_minimum', 'G06: absent required premise is BASIS_MINIMUM',
     ((2, 'BASIS_MINIMUM', ('basis',)),), gate, replace(base, basis_minimum=False))
case('failed_premise', 'G06: present required premise later fails at currency',
     ((6, 'STALE_BASIS', ('basis',)),), gate,
     replace(base, basis_holds=False, required_bad=(('e1', 'STALE'),)))
case('bad_shape', 'Malformed inventory/qualification stays SCHEMA_RECORD',
     ((1, 'SCHEMA_RECORD', ('shape',)),), gate, replace(base, shape_ok=False))
case('reject_real_old_target', 'REJECT has no new ACCEPT-only showing or exclusion checks', (), gate,
     replace(base, outcome='REJECT', projection_changed=True, roots=(Root('r1'),)))
case('reject_never_existing_target', 'REJECT still owes real target reference',
     ((2, 'REF_TARGET', ('target',)),), gate,
     replace(base, outcome='REJECT', target_exists=False))
for state in ('UNAVAILABLE', 'DISPUTED', 'STALE'):
    case('required_evidence_' + state.lower(), 'G04: independently bad evidence with otherwise holding basis',
         ((7, 'OBLIGATION_GATE_EVIDENCE', ('e1',)),), gate,
         replace(base, required_bad=(('e1', state),)))
for cls in ('MATERIAL_UNCERTAINTY', 'BLOCKER', 'NON_MATERIAL_LIMITATION',
            'PROVISIONAL_CONTINUATION', 'PROSPECTIVE_RETENTION_TRIGGER'):
    excluding = cls in {'MATERIAL_UNCERTAINTY', 'BLOCKER'}
    case('class_' + cls.lower(), 'A09: exactly two effective classes exclude U',
         ((7, 'OBLIGATION_GATE_MISSING_RECORDS', ('r1',)),) if excluding else (), gate,
         replace(base, roots=(Root('r1', effective_class=cls),)),
         *('merge_missing_coverage',) if excluding else ('all_classes',))
case('resolved_blocker', 'A08: effective clearance removes only named-root exclusion', (), gate,
     replace(base, roots=(Root('r1', state='RESOLVED'),)))
case('reclassified_carry_blocker', 'A08/A09: screened carry now OPEN/DIRECT/BLOCKER excludes',
     ((7, 'OBLIGATION_GATE_MISSING_RECORDS', ('carry1',)),), gate,
     replace(base, roots=(Root('carry1'),)), 'merge_missing_coverage')
case('blocking_conflict', 'A08: conflicting tips retain original excluding class',
     ((7, 'OBLIGATION_GATE_MISSING_RECORDS', ('r1',)),), gate,
     replace(base, roots=(Root('r1', state='CONFLICT'),)), 'merge_missing_coverage')
for cls in ('NON_MATERIAL_LIMITATION', 'PROVISIONAL_CONTINUATION', 'PROSPECTIVE_RETENTION_TRIGGER'):
    case('benign_conflict_' + cls.lower(), 'Other unresolved root conflicts make coverage unknown',
         ((7, 'OBLIGATION_GATE_COVERAGE', ('r1',)),), gate,
         replace(base, roots=(Root('r1', state='CONFLICT', effective_class=cls),)),
         'ignore_root_conflicts', 'empty_means_complete')
for cls in ('BLOCKER', 'MATERIAL_UNCERTAINTY'):
    case('carried_conflict_' + cls.lower(), 'D §4 retains class and unresolved carry coverage independently',
         ((7, 'OBLIGATION_GATE_MISSING_RECORDS', ('carry1',)),
          (7, 'OBLIGATION_GATE_COVERAGE', ('carry1',))), gate,
         replace(base, roots=(Root('carry1', state='CONFLICT', applicability='CARRY', effective_class=cls),)),
         'conflict_direct_only', 'first_exclusion_only')
case('benign_carried_conflict', 'A carried non-excluding conflict has one root coverage cause',
     ((7, 'OBLIGATION_GATE_COVERAGE', ('carry1',)),), gate,
     replace(base, roots=(Root('carry1', state='CONFLICT', applicability='CARRY',
                               effective_class='NON_MATERIAL_LIMITATION'),)))
for cause in ('enumeration-unknown', 'uncovered-source'):
    case(cause, 'A05/A08: no excluding root does not prove complete coverage',
         ((7, 'OBLIGATION_GATE_COVERAGE', (cause,)),), gate,
         replace(base, coverage_causes=(cause,)), 'empty_means_complete')
case('unscreened_carry', 'A09: carry applicability is unknown, not an applicable BLOCKER yet',
     ((7, 'OBLIGATION_GATE_COVERAGE', ('carry1',)),), gate,
     replace(base, roots=(Root('carry1', state='CARRY', applicability='CARRY', effective_class=None),)), 'empty_means_complete')
case('carry_not_applicable', 'Resolved NOT_APPLICABLE root produces neither exclusion', (), gate,
     replace(base, roots=(Root('carry1', state='RESOLVED', applicability='NOT_APPLICABLE'),)))
case('second_carry_remains', 'A09: clearing one root cannot erase another carry wait',
     ((7, 'OBLIGATION_GATE_COVERAGE', ('carry2',)),), gate,
     replace(base, roots=(Root('carry1', state='RESOLVED', applicability='NOT_APPLICABLE'),
                          Root('carry2', state='CARRY', applicability='CARRY', effective_class=None))), 'empty_means_complete')
case('nonmaterial_required_evidence', 'A09: benign gap class cannot cure required evidence',
     ((7, 'OBLIGATION_GATE_EVIDENCE', ('e1',)),), gate,
     replace(base, required_bad=(('e1', 'UNAVAILABLE'),),
             roots=(Root('r1', effective_class='NON_MATERIAL_LIMITATION'),)))
case('all_three_exclusions', '§6: independent failures reported distinctly at reached step 7',
     ((7, 'OBLIGATION_GATE_EVIDENCE', ('e1',)),
      (7, 'OBLIGATION_GATE_MISSING_RECORDS', ('r1',)),
      (7, 'OBLIGATION_GATE_COVERAGE', ('uncovered-source',))), gate,
     replace(base, required_bad=(('e1', 'DISPUTED'),), roots=(Root('r1'),),
             coverage_causes=('uncovered-source',)), 'first_exclusion_only', 'merge_missing_coverage')
case('q_exclusion_control', 'G04: Q is capped at P; these three U exclusions do not refuse it', (), gate,
     replace(base, qualification='QUALIFIED', required_bad=(('e1', 'UNAVAILABLE'),),
             roots=(Root('r1'),), coverage_causes=('unknown',)), 'exclude_qualified')
for system, schema in (('/1', 1), ('/2', 1), ('/3', 1), ('/4', 1)):
    case('legacy_' + system[1:], 'Old systems/schema retain their boundary; no new code emitted',
         (('legacy', 'UNCHANGED', ()),), gate,
         replace(base, system=system, schema=schema, projection_changed=True))
raw = b'{ "reasons": ["OBLIGATION_PREDICATE_UNMET"], "schema": 1, "kind": "GATE_REFUSAL", "cause": "SHOWING_DRIFT" }'
case('historical_refusal_bytes', 'A01/A11: old bytes, reason and receipt are not re-adjudicated',
     (raw, 'receipt-at-old-head'), lambda v, r: history(*v, reading=r),
     (raw, 'receipt-at-old-head'), 'rewrite_schema1')

case('policy_owner_unbuilt', 'CN1/RN1: reserved vocabulary is not an executable owner',
     ('OWNER_UNBUILT', 'prior-policy'), policy, Adoption(), 'policy_before_owner')
case('policy_schema1', 'No SCHEMA_POLICY output in schema 1 even with hypothetical owner',
     ('SCHEMA1_NO_NEW_CODE', 'prior-policy'), policy, Adoption(schema=1, before_system='/1', target_system='/1', owner_built=True))
case('policy_bad_grammar', 'S42-ADOPTION: reconstructed target policy fails grammar before effect',
     ('SCHEMA_POLICY', 'prior-policy'), policy, Adoption(owner_built=True),
     'policy_is_record', 'admit_then_parse')
case('policy_content_missing', 'Missing content is a reference failure, not bad grammar',
     ('REF_OBJECT', 'prior-policy'), policy, Adoption(owner_built=True, content_available=False))
case('policy_transition_unsupported', 'Unsupported transition cannot reach grammar-code emission',
     ('SCHEMA_UNSUPPORTED', 'prior-policy'), policy,
     Adoption(owner_built=True, transition_supported=False))
case('policy_valid', 'Valid grammar does not establish authorized adoption',
     ('CONTINUE_CHECKS', 'prior-policy'), policy, Adoption(owner_built=True, grammar_valid=True))
case('policy_local_parse', 'Parser/genesis preflight produces no Admission refusal',
     ('LOCAL_PARSE_ERROR', 'prior-policy'), policy, Adoption(local_preflight=True))

from gate_codes_gl import discharge_claim, result_slot
for slot in ('ABSENT', 'NULL', 'UNTYPED_EMPTY', 'GENERAL_NONE', 'NARRATIVE_REF'):
    case('unanswered_' + slot.lower(), 'A02: readable unanswered slot is result-only INCOMPLETE',
         (7, 'CONFORMANCE_RESULT'), result_slot, slot, 'unanswered_is_schema')
case('malformed_slot', 'Unknown field/enum/type retains schema refusal',
     (1, 'SCHEMA_RECORD'), result_slot, 'MALFORMED')
case('typed_empty_slot', 'Typed empty answers the slot, not population coverage',
     None, result_slot, 'TYPED_EMPTY')
case('claimed_discharge_unmet', 'Existing code retains its separate discharge-predicate meaning',
     ((7, 'OBLIGATION_PREDICATE_UNMET', ('claim',)),), discharge_claim, False)
case('claimed_discharge_holds', 'No new gate code is invented for a valid discharge claim',
     (), discharge_claim, True)
case('reshow_then_exclusion', 'A11: old showing first; fresh signature exposes independent U exclusion',
     (((2, 'REF_GATE_SHOWING', ('projection',)),),
      ((7, 'OBLIGATION_GATE_MISSING_RECORDS', ('r1',)),)),
     lambda g, r: (gate(g, r), gate(replace(g, projection_changed=False), r)),
     replace(base, projection_changed=True, roots=(Root('r1'),)), 'drift_is_predicate')

case('drift_and_missing_minimum', 'Both independent step-2 checks fail; no step-7 check is claimed',
     ((2, 'REF_GATE_SHOWING', ('projection',)), (2, 'BASIS_MINIMUM', ('basis',))), gate,
     replace(base, projection_changed=True, basis_minimum=False,
             required_bad=(('e1', 'UNAVAILABLE'),)), 'first_reference_only')
for system in ('/1', '/2', '/3'):
    case('schema2_cannot_adopt_' + system[1:], 'Frozen /4 transition fails before target grammar diagnostic',
         ('SCHEMA_UNSUPPORTED', 'prior-policy'), policy,
         Adoption(owner_built=True, target_system=system))
    case('legacy_policy_key_' + system[1:], 'Schema-1 bad key grammar cannot emit SCHEMA_POLICY',
         ('SCHEMA1_NO_NEW_CODE', 'prior-policy'), policy,
         Adoption(schema=1, owner_built=True, before_system=system, target_system=system))
legacy_claim = b'{"schema":1,"kind":"DISCHARGE_REFUSAL","cause":"CLAIM","reasons":["OBLIGATION_PREDICATE_UNMET"]}'
case('historical_claim_not_reinterpreted', 'A different old predicate refusal retains its own meaning and receipt',
     (legacy_claim, 'receipt-at-old-head'), lambda v, r: history(*v, reading=r),
     (legacy_claim, 'receipt-at-old-head'), 'rewrite_schema1')
modern = b'{ "schema": 2, "kind": "GATE_REFUSAL", "reasons": ["REF_GATE_SHOWING"] }'
case('historical_schema2_control', 'The wrong upgrade branch must not rewrite already-schema-2 bytes',
     (modern, 'receipt-at-schema2-head'), lambda v, r: history(*v, reading=r),
     (modern, 'receipt-at-schema2-head'))
