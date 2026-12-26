"""Derivation Engine (Manual §26.1): the four strata S0-S3 and every query over
them. A pure function of the ledger prefix and the content it names (§5.1):
never writes canonical state, chooses the current prefix or reads the live
integration ref, the clock, the network or the environment (§26.2).

``derive(chain, trees)`` is the entry point: ``trees`` maps a commit identity to
its content tree, so derivation itself reads no Git. ``consequences`` adds the
S3 kernel. A derivation checkpoint (``History.checkpoint``) resumes the S0 fold
and equals derivation from scratch; storing it is its caller's.
"""

from ssds.content import in_full  # for the interface, which reads no content (F6)
from ssds.content import UnrepresentablePath  # for Admission, which reads no content (F4)

from . import queries
from .missing_records import missing_records as missing_record_source, reference_codes as missing_record_reference_codes
from .gate_core import (gate_preview, gate_preview_basis, PREVIEW_FORMAT, CORE_FORMAT, gate_core as gate_core_projection,
                        gate_core_basis, gate_material_projection, retained_core_format, reconstruct_gate_core)
from .queries import consulted, imported_status  # another ledger's consultation (Phase G plan §3.7 8d)
from .queries import unconsulted_reason  # why a git pin names no triple (gate-lift plan R169)
from .queries import newer_accepted  # the mapped subject's accepted current triple (gate-lift plan R175)
from .baseline import BaselineStructure, baseline_structure, genesis_structure_problems
from .execution import configuration as run_configuration
from .execution import effective_bound_hours, execution_basis, outcome_problems
from .frames import (Frame, Transformation, frame_at, frame_destination, frame_submission, frame_state,
                     in_enactment_frame, integration_fields, integration_frame_at, integration_target, transformation_of)
from .icommit import IntegrationCommit, collected_offer_spec, fence_spec, icommit_spec, rebase_identity_refused
from .reattest import current_result, is_reattestation, other_answers, reattests, spending_answers
from .context import derived_context, producing_context  # R41's one owner, for Admission too (F-S24c)
from .history import DERIVATION_VERSION, CheckpointInvalid, History, TreeSource, expected_head
from .history import forbidden_repositories, repositories_at, repository_lists  # the list in force (R167-R168)
from .outcomes import ADVERSE_CONSULTATION, adverse, passing
from .offers import (OfferIntegrationCheck, collection_tree, admitted_offer_position, human_offer_base, integration_offer_check,
                     offer_dispositions, offer_review_accepts, dispatcher_collection, collected_offer, collected_task,
                     collection_record, collection_system)
from .offer_basis import judgment_bases, offer_disclosure
from .publication import Undecidable
from .publication import accepts as publication_accepts  # R100's one predicate, read at Admission's four sites (L7c)
from .pem import pem_root_problems, ungoverned_pem_subject
from .reading import is_reading
from .reading import read as read_reading
from .realization import context_system_available, on_minus
from .realization import read as read_realization
from .realization import reads_units
from .regression import Fall, collateral
from .reports import Reports, allowed_outcomes
from .attention import Attentions, Classification, content_ref_problems, resumption_blockers  # L8m (R181-R192)
from .attention import blocking_reports, resumption_waits  # the suspension trigger and resume condition (L9e-R3, R4)
from .attention import active as attention_active
from .attention import NINE_KINDS  # which kinds the attention module answers for, to a view
from .roles import ROLE_TEMPLATES, role_permits
from .judgment import supersession_target
from .coverage_requests import is_coverage
from .trust import TrustRoots, lineage_closure, stored_attestations, trust_roots
from .s3 import Consequences, Finding, Obligation, abandoned_surfaced, corrupt_from
from .state import UNKNOWN, F, ForeignChange, P, Policy, RunnerClass, T, State, triple_key
from .state import fenced_by, publication_effect  # R104's queries, which Admission's procedure reads (L7c)
from .state import policy_at  # the policy in force, which Admission's identity check reads (gate-lift plan R167)
from .structural import FROZEN, adopted_elements_ok, adoption_codes, adoption_frame
from .conformance import check_basis, params_key, record_params, runner_read
from .support import Support
from .enactment import Enactment, enactment_preflight
from .human_carrier import HumanCarrier, carrier_for_record, carrier_pair, requests_human_carrier
from .mode_moves import move_approval_code, subject_mode_problems, transition_problems
from .cutover import conditions as cutover_conditions, records as cutover_records, transition_problems as cutover_problems
from .cutover import staged_integrations as staged_cutover_integrations
from .rollback import transition_problems as rollback_problems
from .rollback import citations as rollback_citations  # R1: the inspector's signed-baseline citation projection
from .carrier_deltas import mismatches as delta_mismatches  # SD-264: /1-/3 report-only replay diagnostic
from .rollback import exits as rollback_exits, integration_codes as unit_rollback_codes  # R5/R7 at integration
from .unit_cutover import destinations as unit_cutover_destinations, integration_codes as unit_cutover_codes
from .legacy_release import eligible_releases, release_problems, subject_release_problems
from .reconstruction import ReconstructionStatus, reconstruction_reference_code, reconstruction_status
from .extension import integration_trial, trial
from .writescope import cutover_authorized, outside_scope, protected_touched
from .workflow import AGENT_ROLES, NO_ACCEPT_KINDS, READY, Workflow, principal_system


def derive(chain, trees: TreeSource, position: int | None = None, checkpoint: bytes | None = None,
           ancestry=None, parents=None) -> Support:
    """The derived state ``D_n`` of a verified chain at ``position`` (default: the last readable position);
    ``ancestry`` is the commit-graph reader publication classification needs (§22.2), ``parents`` the product
    repository's parent reader (L4a)."""

    return Support(State(History(chain, trees, checkpoint, ancestry, parents), position))


def consequences(chain, trees: TreeSource, position: int | None = None, checkpoint: bytes | None = None,
                 ancestry=None, parents=None) -> Consequences:
    """``D_n`` with its S3 kernel: findings, obligations and whether the view may assert currentness."""

    return Consequences(derive(chain, trees, position, checkpoint, ancestry, parents))


__all__ = [
    "KNOWN_ANALYZER_SETS", "policy_refusal_detail", "CORE_FORMAT", "gate_core_projection", "gate_core_basis", "gate_material_projection", "retained_core_format",
    "reconstruct_gate_core", "gate_exclusions",
    "missing_record_source", "missing_record_reference_codes", "is_coverage", "lineage_closure", "stored_attestations",
    "Attentions", "Classification", "NINE_KINDS", "attention_active", "blocking_reports", "content_ref_problems", "resumption_blockers",
    "resumption_waits",
    "OfferIntegrationCheck", "Reports", "admitted_offer_position", "integration_offer_check", "offer_dispositions", "offer_review_accepts",
    "judgment_bases", "offer_disclosure", "dispatcher_collection", "collected_offer", "collected_task", "collection_tree",
    "collection_record", "collection_system", "collected_offer_spec",
    "newer_accepted",
    "BaselineStructure", "CheckpointInvalid", "Consequences", "DERIVATION_VERSION", "F", "Finding", "History",
    "ForeignChange", "Obligation", "P", "Policy", "RunnerClass", "genesis_structure_problems", "State", "Support", "T", "TreeSource", "TrustRoots", "Workflow", "principal_system", "ADVERSE_CONSULTATION", "adverse", "passing", "allowed_outcomes", "queries", "consulted", "imported_status", "unconsulted_reason", "repositories_at", "repository_lists", "forbidden_repositories", "policy_at", "baseline_structure", "consequences", "trust_roots",
    "derive", "trial", "check_basis", "params_key", "record_params", "runner_read", "ROLE_TEMPLATES", "role_permits", "supersession_target", "triple_key",
    "Frame", "Transformation", "frame_at", "integration_trial", "frame_destination", "integration_fields", "integration_frame_at", "integration_target", "frame_submission", "frame_state", "transformation_of", "cutover_authorized", "outside_scope", "protected_touched",
    "IntegrationCommit", "fence_spec", "icommit_spec", "in_enactment_frame", "rebase_identity_refused", "current_result", "is_reattestation", "other_answers", "reattests", "derived_context", "producing_context", "spending_answers",
    "FROZEN", "adopted_elements_ok", "adoption_codes", "adoption_frame", "AGENT_ROLES", "NO_ACCEPT_KINDS", "READY", "UNKNOWN", "context_system_available", "on_minus", "read_realization", "reads_units", "Fall", "collateral", "is_reading", "read_reading",
    "execution_basis", "run_configuration", "outcome_problems", "effective_bound_hours", "pem_root_problems",
    "ungoverned_pem_subject", "in_full", "UnrepresentablePath", "expected_head", "Undecidable", "publication_accepts",
    "abandoned_surfaced", "corrupt_from", "fenced_by", "publication_effect", "Enactment", "enactment_preflight", "eligible_releases",
    "unit_cutover_destinations", "unit_cutover_codes", "cutover_conditions", "cutover_records", "cutover_problems", "staged_cutover_integrations", "rollback_problems", "rollback_citations", "delta_mismatches", "rollback_exits", "unit_rollback_codes", "carrier_for_record", "requests_human_carrier", "move_approval_code", "subject_mode_problems", "transition_problems", "release_problems", "subject_release_problems", "ReconstructionStatus", "reconstruction_reference_code", "reconstruction_status",
]

from .missing_records import gate_exclusions

# L9h: the known pinned identities, never a host-analyzer fallback.
from .state import KNOWN_ANALYZER_SETS, policy_refusal_detail, record_ruleset
