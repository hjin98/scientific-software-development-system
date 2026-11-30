"""S-43 diagnostic semantics (accepted, SD-284); finite design model, no production imports.

All facts about source closure, signatures, currentness, schema selection and owner
availability are supplied inputs. This model neither implements Admission nor
qualifies an adoption owner, retained history, S3 projection or candidate ending.
"""
from dataclasses import dataclass
import json

NEW_CODES = frozenset({
    'REF_GATE_SHOWING', 'OBLIGATION_GATE_EVIDENCE',
    'OBLIGATION_GATE_MISSING_RECORDS', 'OBLIGATION_GATE_COVERAGE', 'SCHEMA_POLICY',
})
EXCLUDING = frozenset({'MATERIAL_UNCERTAINTY', 'BLOCKER'})


def members(schema, reading='proposed'):
    """Only the five-member delta, NOT a replacement for the full frozen vocabulary."""
    if reading == 'extend_schema1' and schema == 1:
        return NEW_CODES
    if schema != 2:
        return frozenset()
    return NEW_CODES - {'SCHEMA_POLICY'} if reading == 'defer_policy' else NEW_CODES


@dataclass(frozen=True)
class Root:
    identity: str
    state: str = 'OPEN'             # OPEN, CONFLICT, CARRY or RESOLVED
    applicability: str = 'DIRECT'   # DIRECT, CARRY, NOT_APPLICABLE
    effective_class: str | None = 'BLOCKER' # supplied S3 class; original class on CONFLICT


@dataclass(frozen=True)
class Gate:
    schema: int = 2
    system: str = '/4'
    outcome: str = 'ACCEPT'
    qualification: str = 'UNQUALIFIED'
    shape_ok: bool = True
    target_exists: bool = True
    core_reconstructs: bool = True
    projection_changed: bool = False
    head_changed: bool = False
    basis_minimum: bool = True
    basis_holds: bool = True
    required_bad: tuple = ()        # (evidence identity, UNAVAILABLE/DISPUTED/STALE)
    roots: tuple = ()
    coverage_causes: tuple = ()     # uncovered identities, enumeration failure; conflicts derive below


def gate(g, reading='proposed'):
    """Reached-boundary diagnostics as (step, code, identities), not a full admission verdict.

    Earlier failures suppress later dependent checks here. After reconstruction,
    independent showing/minimum failures at step 2 are collected; at step 7, all
    independent exclusions are returned. This is not a full step-2 checker. Empty output means only that these
    selected checks pass; it never means admitted, discharged or authority granted.
    """
    if g.schema != 2 or g.system != '/4':
        return (('legacy', 'UNCHANGED', ()),)
    if not g.shape_ok:
        return ((1, 'SCHEMA_RECORD', ('shape',)),)
    if not g.target_exists:
        return ((2, 'REF_TARGET', ('target',)),)
    if g.outcome != 'ACCEPT':
        return ()
    if not g.core_reconstructs:
        return ((2, 'REF_OBJECT', ('core',)),)
    changed = g.projection_changed or (reading == 'latest_head' and g.head_changed)
    reference_failures = []
    if changed and reading != 'ignore_showing':
        code = 'OBLIGATION_PREDICATE_UNMET' if reading == 'drift_is_predicate' else 'REF_GATE_SHOWING'
        reference_failures.append((7 if reading == 'drift_is_predicate' else 2, code, ('projection',)))
    if not g.basis_minimum:
        reference_failures.append((2, 'BASIS_MINIMUM', ('basis',)))
    if reference_failures:
        return tuple(reference_failures[:1] if reading == 'first_reference_only' else reference_failures)
    if not g.basis_holds:
        return ((6, 'STALE_BASIS', ('basis',)),)
    if g.qualification != 'UNQUALIFIED' and reading != 'exclude_qualified':
        return ()
    out = []
    if g.required_bad:
        out.append((7, 'OBLIGATION_GATE_EVIDENCE', tuple(x[0] for x in g.required_bad)))
    classes = EXCLUDING if reading != 'all_classes' else None
    roots = tuple(r.identity for r in g.roots if ((r.state == 'OPEN' and r.applicability == 'DIRECT')
                      or (r.state == 'CONFLICT'
                          and (reading != 'conflict_direct_only' or r.applicability == 'DIRECT')))
                  and (classes is None or r.effective_class in classes))
    if roots:
        code = 'OBLIGATION_GATE_COVERAGE' if reading == 'merge_missing_coverage' else 'OBLIGATION_GATE_MISSING_RECORDS'
        out.append((7, code, roots))
    causes = tuple(g.coverage_causes) + tuple(r.identity for r in g.roots
                                            if (r.state != 'RESOLVED' and r.applicability == 'CARRY')
                                            or (r.state == 'CONFLICT' and r.effective_class not in EXCLUDING
                                                and reading != 'ignore_root_conflicts'))
    if causes and reading != 'empty_means_complete':
        code = 'OBLIGATION_GATE_COVERAGE'
        out.append((7, code, causes))
    return tuple(out[:1] if reading == 'first_exclusion_only' else out)


def ends_candidate(codes, reading='proposed'):
    """Restricted F35 probe: REGRESSION is the existing merit-code control."""
    merit = {'REGRESSION'} | (NEW_CODES if reading == 'gate_wait_is_merit' else set())
    return bool(codes) and all(c in merit for c in codes)


def history(raw, receipt, reading='proposed'):
    """Symbolic retained replay, with a semantic schema-upgrade wrong reading.

    The supplied receipt belongs to these original bytes/head. Decode only to
    select the illustrative wrong branch; this is not a real refusal codec.
    """
    record = json.loads(raw)
    if reading == 'rewrite_schema1' and record['schema'] == 1:
        record['schema'] = 2
        if record.get('kind') == 'GATE_REFUSAL' and record.get('cause') == 'SHOWING_DRIFT':
            record['reasons'] = ['REF_GATE_SHOWING' if c == 'OBLIGATION_PREDICATE_UNMET' else c
                                 for c in record['reasons']]
        raw = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
        receipt = 'replayed-at-new-head'  # wrong: replaces the position-specific receipt
    return raw, receipt


@dataclass(frozen=True)
class Adoption:
    schema: int = 2
    before_system: str = '/4'
    target_system: str = '/4'
    owner_built: bool = False
    transition_supported: bool = True
    content_available: bool = True
    grammar_valid: bool = False   # target-system grammar, under previous-ruleset validation
    local_preflight: bool = False


def policy(a, reading='proposed'):
    """Symbolic lifecycle refusal OUTPUT, never an admitted RULESET_ADOPTION or ledger append.

    This local model does not assign ordinary-request step numbers to lifecycle
    validation. S42-ADOPTION is the exact post-reconstruction, pre-effect step.
    'CONTINUE_CHECKS' is not an adoption success.
    """
    if a.local_preflight:
        return ('LOCAL_PARSE_ERROR' if not a.grammar_valid else 'CONTINUE_CHECKS', 'prior-policy')
    if not a.owner_built and reading != 'policy_before_owner':
        return ('OWNER_UNBUILT', 'prior-policy')
    frozen_transition = (a.before_system != a.target_system
                         and {'/3', '/4'}.intersection((a.before_system, a.target_system)))
    if not a.transition_supported or frozen_transition:
        return ('SCHEMA_UNSUPPORTED', 'prior-policy')
    if not a.content_available:
        return ('REF_OBJECT', 'prior-policy')
    if not a.grammar_valid:
        if a.schema != 2 or a.target_system != '/4':
            return ('SCHEMA1_NO_NEW_CODE', 'prior-policy')
        code = 'SCHEMA_RECORD' if reading == 'policy_is_record' else 'SCHEMA_POLICY'
        return (code, 'selected-invalid-policy' if reading == 'admit_then_parse' else 'prior-policy')
    return ('CONTINUE_CHECKS', 'prior-policy')


def result_slot(slot, reading='proposed'):
    """Schema-2 /4 result-only check; other record checks are outside this probe."""
    if slot == 'MALFORMED':
        return (1, 'SCHEMA_RECORD')
    if slot == 'TYPED_EMPTY':
        return None
    return (1, 'SCHEMA_RECORD') if reading == 'unanswered_is_schema' else (7, 'CONFORMANCE_RESULT')


def discharge_claim(holds, reading='proposed'):
    """Existing claimed-discharge predicate; it does not own gate-source exclusions."""
    return () if holds else ((7, 'OBLIGATION_PREDICATE_UNMET', ('claim',)),)
