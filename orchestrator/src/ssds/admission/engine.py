"""One Admission process for one ledger (Manual §8, §22.4; catalogue §8.1-§8.4, §9.1, §22.1-§22.4).

It holds the admitted head, takes requests in queue order, validates each against that head (steps 1-9) and appends
exactly one entry recording the decision, then distributes the entry's checkpoint to the witnesses and reports it
admitted once a quorum holds it (§22.4). A repeated identical request returns the recorded decision and appends
nothing. What Admission does not yet accept fails closed (``gated``: ``SCHEMA_UNSUPPORTED``, §8.3 step 1).

Integrating requests are built (gate-lift plan §4.9, L7a-L7e; the integration design I5-I10): a request carrying
its candidate and claiming its producing task's item obligation is judged on ``Y`` in ``D_n[Y]`` at the reconciled
head (``integration_frame``, ``integration_codes``, ``pending_codes``); an accepted one appends I8's entry, its
``C_n`` materialized and retained (R95). With a publisher composed (``admission.publish``, tests and explicit scratch
compositions only; the production composition root wires none, R109), Admission reads the live integration ref
itself and runs §22.3's procedure on the latest pending publication effect before each append: its own
compare-and-swap, the takeover wait and fencing absorptions, the next entry observing ``C_n`` or an equivalent
publication, or an absorption of anything else (R93, R101, R102). Without one, ``obs`` is the caller's, and an
effect pending at ``B_n`` halts Admission rather than being absorbed. A principal's candidate integrates in the request
that fixes it (L7f, R118-R121; SD-179, SD-180), or after its review for case C's route-1 uncertainty (R124, R125;
SD-181). Still refused: an adopting integration (A12), a human-produced candidate (L8), and, on the real shadow ledger,
every candidate and ``TASK_RESULT`` (F1, ``shadow_boundary``).
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import secrets
from bisect import bisect_left
from itertools import chain as contexts_in_order
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ssds.ledger import qualification as resources  # the home's resource limits (GR57, GR58)
from ssds.core.api.v1 import canonical_json
from ssds.ledger.read import (active_schema, schema_after, migration_problems as schema_migration_problems,
                                   record_version_code, entry_record_problems, refused_before_activation)
from ssds.derivation import (Frame, History, HumanCarrier, NO_ACCEPT_KINDS, State, Support, carrier_pair, Transformation, TreeSource, Undecidable, Workflow,
                             adopted_elements_ok, adoption_codes, corrupt_from, reads_units, adoption_frame, derive,
                             fence_spec, fenced_by, frame_at, frame_state, icommit_spec, in_enactment_frame,
                             integration_fields, integration_frame_at, integration_target, outside_scope, passing,
                             protected_touched, publication_accepts, publication_effect, rebase_identity_refused,
                             transformation_of, trial, trust_roots)
from ssds.derivation import policy_at, repository_lists  # R167: [identity] designated, and the lists declared
from ssds.derivation import expected_head as fold_expected_head  # the fold's one owner (gate-lift plan R100)
from ssds.derivation import enactment_preflight, principal_system
from ssds.derivation import admitted_offer_position, human_offer_base, integration_offer_check, offer_review_accepts
from ssds.derivation import dispatcher_collection, record_ruleset
from ssds.derivation import cutover_authorized  # SD-260/S-39: the one shared plan-cutover scope predicate
from ssds.derivation import UnrepresentablePath  # §8.6, Amendment A25
from ssds.derivation import attention_active, content_ref_problems  # L8m's step-1 content rules (R185)
from ssds.derivation import unit_cutover_destinations, unit_cutover_codes, staged_cutover_integrations, cutover_conditions, cutover_problems, move_approval_code, reconstruction_reference_code, release_problems, requests_human_carrier, subject_mode_problems, subject_release_problems, transition_problems
from ssds.derivation import FROZEN, triple_key
from ssds.derivation import rollback_problems  # 7b-iii's shared lifecycle owner, Admission and replay
from ssds.derivation import rollback_exits, unit_rollback_codes  # 7b-iii-R5/R7: native unit exits at integration
from ssds.ledger.append import (AppendFailed, AppendRefused, AppendUnavailable, HostKey, append_entry, import_commits,
                                retirement_body, retirement_statement, seal, write_checkpoint, write_retirement)
from ssds.ledger.restore import (append_on_side, borrowing, discard_rebuilt, rebuild, replace_repository, replacing,
                                 restore_head, settle_replacement, source_view)
from ssds.ledger.qualification import (JSON_BYTES, NOTICE_BOUND, IncidentVerdict, RECOVERY_RECORDS, SETTLE_ATTEMPTS, Checkpoint, FileWitness,
                                       GitWitness, HighWaterMark, HomeRefused, Notice, PinnedGenesis, Qualification,
                                       Scope, StateRefused, WitnessModel, WitnessSpec, asked, checkpoint_body,
                                       checkpoint_message, closing_record, currentness, deployment, host_keys,
                                       incident_body, incident_entry, incident_record, incident_signature,
                                       incident_verdict, is_file_digest, is_recovery, lineage_witnesses,
                                       noticed, publish_private, qualify, qualify_segments, readable_ledger, retires,
                                       same_ledger, scope_of, segments, stages, witness_object)
from ssds.ledger.read import (ChainRejected, CUTOVER_RULESET, JOINT_FIXTURE_SYSTEMS, TARGET_TYPES, is_rollback, is_subject_cutover, is_unit_cutover, rollback_form_refusal, MODE_INHERITANCE_SYSTEMS, LedgerEntry, Remnant, entry_violations, is_unit, is_commit, newer_version, reachable, read_chain, record_id, record_violations, remnants,
                              stored_files, stored_ref, submits, transformation_id, torn_packs, unusable_packs, verify_sshsig, with_id,
                              witness_ref)

from .authenticate import authenticate, reissued_tasks, retained, retained_attestations, stored_attestations
from .authorize import authorize
from .checks import (changes_content, content_identity, gate_reference_diagnostics, guarded_member, incident_refusal, is_reattestation, lifecycle_refusal, on_merits, over_bounds, producing_context, record_problems,
                     referenced_objects, referenced_records, referenced_revisions, request_problems, target_references,
                     transformation_named, unread_core, verified_objects)
from .genesis import NOTHING_SIGNED, AdmissionHome, KeyUnusable, kept_for_ledger, reaching, signing_key, unfit
from .lifecycle import (IDENTITY_KINDS, identity_problems, lifecycle_message, lifecycle_problems, migration_problems,
                        redaction_problems, retirement_problems)
from .loss import Checked, Choice, Lost, Reading, entries_shown, in_force as loss_in_force, new_model, controls_problems, \
    _reordered, statements_shown, witnesses_named
from .reach import Reach, Wanted
from .currency import Currency
from .evidence import (assessment_references, custody_problems, reading_shape, realization_references,
                       realization_shape)
from .legality import PRINCIPAL_DECISIONS, RETAINED, Legality, Retained, conformance_alone, gate_refusal
from .publish import PublicationFailed, PublishRefused
from .ruleset import (AdoptionInvalid, LifecycleRefused, impact as adoption_impact,
                      record_guard as adoption_record_guard, selected_policy)
from .request import (REPORT_KINDS, AdmissionHalted, BoundaryRefused, EntryInvalid, PublicationWaiting, never_lost,
                      request_id, snapshot_secret_detected, without_request_id)

#: How many times a writer that loses the ledger's compare-and-swap re-reads and revalidates before it halts.
_CAS_ATTEMPTS = 3
#: What a refusal for the key begins with, for an entry that is already there (Phase H H7R1).
_UNHELD = ("Entry {} is in the ledger, and its checkpoint is not yet at enough witnesses. This start signed nothing and "
           "wrote nothing.")
#: What a halt adds at a genesis that its witness, which answers, does not hold: no start finishes it (Phase H H4R2).
_UNWRITTEN = ("Its first receipt was never written, or the witness has lost what it held. If this home and its witness were "
              "never put back from a copy, and nothing was lost from the witness, repeat the genesis command with the same "
              "signature. If you do not know that, change nothing, keep every copy, and ask.")
#: The same for a genesis with several witnesses (Phase H H3R11).
_UNWRITTEN_SET = ("Not all of its first receipts were written, or a witness has lost what it held. If this home and its "
                  "witnesses were never put back from a copy, and nothing was lost from a witness, repeat the genesis "
                  "command with the same signature. If you do not know that, change nothing, keep every copy, and ask.")
#: Why no recovery kind is judged beside a witness's file that cannot be read, and the way on (Phase H H7R3).
_UNREAD = ("a file or folder at a witness cannot be read, and it may forbid this: {}. Make the file readable, put a "
           "verified copy of it from another witness in its place, or take that witness away, which is a deliberate act: "
           "it is then silent")
#: ``qualification``'s default: the mark is read there.
_STORED: Any = object()


class IncidentOpen(AdmissionHalted):
    """An open security incident leaves this request undecided (§24.2)."""


_INCIDENT_LIFECYCLES = frozenset({"KEY_LIFECYCLE", "REDACTION_NOTICE", "LEDGER_LOSS", "FORK_RESOLUTION",
                                  "WITNESS_SET_REDESIGNATION", "LINEAGE_RETIREMENT"})


class _ObservationMoved(AdmissionHalted):
    """The live integration ref moved between R93's two reads (gate-lift plan §4.9): nothing was appended. A request
    returns to the start of its attempt, a kind of retry bounded on its own; a signed lifecycle record is refused.
    ``live`` is the head that was read."""

    def __init__(self, why: str, live: str) -> None:
        super().__init__(why)
        self.live = live


class _MarkMoved(AppendRefused):
    """The high-water mark moved between a recovery's evidence and its append: nothing was appended, and the evidence
    is computed again (Phase H HR6, R26-3)."""


class RetirementRefused(AdmissionHalted):
    """A recovery request on a ledger that something read shows retired: refused, whatever its kind (C-RET; Phase H
    HR12). ``evidence`` is what shows it; ``trial`` is the verdict of F51's trial, where one was made."""

    def __init__(self, evidence: tuple[dict[str, Any], ...], trial: Qualification | None = None) -> None:
        shown = "; ".join(f"witness {e['witness']['id']} at {e['witness']['location']} holds its statement"
                          if "witness" in e else f"entry {e['position']} ({e['digest']}) retires it" for e in evidence)
        super().__init__(f"the ledger is retired: {shown}. Nothing is appended to it (§24.2; C-RET, reading F50)")
        self.evidence = evidence
        self.trial = trial


@dataclass(frozen=True)
class PendingEffect:
    """The latest pending publication effect (gate-lift plan §4.9, R101; the integration design I9): the entry at
    ``position`` with an effect ``base -> target`` whose ``pub`` is ``PENDING`` (only null-``obs`` recovery entries
    follow it), the admission ``n`` it is attributed to (itself, or the admission a fence fences, L6's R77), and
    whether it is a fence's."""

    position: int
    admission: int
    base: str
    target: str
    fence: bool


def pending_effect(history: Any, position: int | None = None) -> PendingEffect | None:
    """R101's "which effect" in ``history`` at ``position`` (default its last readable one): the latest entry with a
    publication effect (``publication_effect``, R104), when no later entry carries ``obs`` (§22.2: the first later
    entry carrying ``obs`` reconciles it; §22.1: a recovery entry carries none). A later entry carrying ``obs`` and no
    effect means nothing is pending. It reads the ledger alone."""

    entries = history.chain.entries
    for m in range(history.last if position is None else position, 0, -1):
        effect = publication_effect(history, m)
        if effect is not None:
            fence = entries[m].entry["entry_kind"] == "ABSORPTION"
            return PendingEffect(m, fenced_by(history, m) if fence else m, effect[0], effect[1], fence)
        if entries[m].entry.get("obs") is not None:
            return None
    return None

#: The validation steps after step 2 that are not realized yet (Phase F steps 3-5). Step 8 is built at L5e
#: (`step8_codes`; SD-71's deferral ended, SD-72's F42 kept for records-only adoptions, SD-167).
UNREALIZED_STEPS: tuple[str, ...] = ()


def salvageable(record: Mapping[str, Any]) -> bool:
    """Preserve L8e's exclusion for offers on all rejection paths."""
    return record.get("kind") != "INTAKE_OFFER"


def gate_reject_salvage_codes(record: Mapping[str, Any], currency: Currency, trial: Any) -> set[str]:
    """SD-258/SD-259, /4 salvage only: a real required gate, its holder and its retained core.

    Reference existence includes historical admitted states and known frames (§8.3 step 2). An adverse
    judgment's own currency is irrelevant (§5.10 (d), §8.3 step 6): a late REJECT may name an old gate triple.
    Holder authority is read at the rejecting head/in its current declared frame. This is not the ACCEPT
    producer or its revision-assessments-first check (§8.3 step 7).
    """
    if record["kind"] != "GATE_DECISION" or record["outcome"] != "REJECT":
        return set()
    located = currency.locate(record, trial)
    s = located[0].s if located is not None else currency.head.s
    target = record["target"]
    triple = target["subject"]
    subject = triple["subject"]
    key = tuple(triple[k] for k in ("subject", "scope_id", "rev"))

    def historical():
        head = currency.head.s
        for position in range(head.n, -1, -1):
            at = State(head.h, position)
            yield at
            if isinstance(record["frame"], Mapping):
                named = record["frame"]["transformation"]
                x = transformation_of(at, named)
                if x is not None:
                    frame = frame_at(head.h, position, x, at.enactment(named))
                    if frame.exists:
                        yield State(head.h, position, frame)

    for context in contexts_in_order((s,), historical()):
        structure = context.view.structure
        if subject in structure.units and structure.subj(subject) == subject \
                and structure.kind(subject) not in NO_ACCEPT_KINDS and context.mode(subject) in ("NATIVE", "LEGACY") \
                and context.subject_triple(subject) == key:  # A19 effect 2: required_gate decides a LEGACY item gate
            domain = structure.domain(subject)
            if Workflow(Support(context)).required_gate({"gate": target["gate"], "subject": triple}) is not None:
                break
    else:
        return {"REF_TARGET"}
    codes = gate_holder_codes(record, s, domain)
    if target["core"] not in trial.s.h.objects:
        codes.add("REF_OBJECT")
    return codes


def gate_holder_codes(record: Mapping[str, Any], s: Any, domain: str | None) -> set[str]:
    holders = s.policy.get(domain, "gate_holders", None)
    return set() if record["actor_class"] == "HUMAN" and record["actor"] in (holders or ()) else {"AUTH_ACTOR"}


def gate_accept_codes(record: Mapping[str, Any], currency: Currency, trial: Any) -> set[str]:
    """Step 3 for an ``ACCEPT`` on ``/4``: a holder the policy in force designates (detailing §5). Step 2 already held
    its target to the current triple of its frame."""
    located = currency.locate(record, trial)
    s = located[0].s if located is not None else currency.head.s
    return gate_holder_codes(record, s, s.view.structure.domain(record["target"]["subject"]["subject"]))


def blocking(refused: Iterable[tuple[str, tuple[str, ...]]], alone: Iterable[tuple[str, tuple[str, ...]]]) -> list:
    """The refusals that reject their request: all but those refused alone (an ineligible adjudication), which
    leave the decision to the rest of it (catalogue §8.3 step 3; review 8d274c4 B3). The one rule both the
    fail-closed check and the decision read."""

    alone = set(alone)
    return [r for r in refused if r not in alone]


#: The reserved leaves whose declaration keys SD-69's in-place repair adopts (Q-F7; reading F120).
RESERVED_LEAVES = frozenset({"ssds.manifest", "ssds.policy"})
#: The declaration fields a new reserved leaf carries: never ``part_of`` or ``renamed_from``, which reach other units
#: (review of 6de6cf0d, N1); SD-69's repair adds two leaves and promotes nothing.
LEAF_FIELDS = frozenset({"kind", "role", "subject", "scope"})


def shadow_boundary(request: Any) -> str | None:
    """The real shadow ledger's boundary (reading F1, F120): why ``request`` is refused before validation, or None.
    It refuses a candidate; a record whose kind Phase F does not accept, the reading of F1's "records whose checks
    belong to a later phase", fixed at Phase F's set however Phase G grows ``_ACCEPTED`` (``_BOUNDARY_KINDS``;
    Phase G plan reading GR13); a disposition other than an ``ABSORB`` of a delta, and an ``ABSORB`` whose delta
    its request does not adopt (GR13: both passed this boundary until Phase G); and an adoption other than SD-69's,
    an ``ABSORB`` of a reserved leaf's declaration key by a disposition in the same request, on one of the leaf's
    own fields (``LEAF_FIELDS``). A request that is no object goes to validation, which records its rejection."""

    if not isinstance(request, Mapping):
        return None
    for name in ("candidates", "records", "adopted_deltas"):
        if not isinstance(request.get(name, []), list):
            return f"{name}: not a list (F1)"
    if request.get("candidates"):
        return "a candidate: the real shadow ledger observes and never publishes (F1)"
    records, deltas = request.get("records", []), request.get("adopted_deltas", [])
    for record in records:
        if not isinstance(record, Mapping) or not isinstance(record.get("kind"), str):
            return "a record that is no object with a kind (F1)"
        if record["kind"] not in _BOUNDARY_KINDS:
            return f"a {record['kind']} record: its checks belong to a later phase (F1)"
        if record["kind"] == "INTAKE_DISPOSITION" and (
                record.get("outcome") != "ABSORB" or target_type(record) != {"delta"}):
            return "a disposition beyond SD-69's ABSORB of a delta: not on the real shadow ledger (F1; GR13)"
    absorbed = [r["target"] for r in records if r["kind"] == "INTAKE_DISPOSITION"]
    adopted = [{"absorption": d.get("absorption"), "key": d.get("key")} for d in deltas if isinstance(d, Mapping)]
    adopted = [d for d in adopted if TARGET_TYPES["delta"](d)]  # flat, so comparing it needs no stack
    if any(target not in adopted for target in absorbed):
        return ("an ABSORB beyond SD-69's adoption, with no adopted delta of its own: not on the real shadow ledger "
                "(F1; GR13)")
    if len(adopted) < len(deltas) or any(
            len(d["key"]) != 2 or d["key"][0] not in RESERVED_LEAVES or d["key"][1] not in LEAF_FIELDS
            or d not in absorbed for d in adopted):
        return "an adoption beyond SD-69's repair of the reserved leaves: Phase G's, or the stakeholder's (F120)"
    return None


@dataclass(frozen=True)
class Decision:
    request_id: str
    decision: str  # ACCEPT or REJECT
    reasons: tuple[str, ...]
    admitted: tuple[str, ...]  # record ids
    refused: tuple[tuple[str, tuple[str, ...]], ...]
    position: int
    appended: bool  # False when the decision was already recorded


@dataclass(frozen=True)
class Source:
    """Another chain of the ledger, as an operator names it (Phase H HR13): an absolute local path to a replica or a
    clone, and the entry commit to continue from, by default the one its ledger ref is at. With no path it is the
    replica's own chain up to that commit: a step back (HR25). ``genesis`` is the digest of the ledger's genesis entry, for
    a home that pins none and whose replica does not show it (HR31)."""

    path: Path | None
    head: str | None = None
    genesis: str | None = None


#: What gives the trees, the commit graph and the parent reader of a repository, while it is open.
Readers = Callable[[Path], contextlib.AbstractContextManager[tuple[Any, Any, Any]]]


@dataclass
class _Damaged:
    """A replica that is lost or damaged, while a request puts a new repository in its place (Phase H HR31)."""

    why: str
    held: contextlib.ExitStack  # everything that is open meanwhile
    files: dict[str, tuple[int, ...]] | None = None  # what the folder held when it was first read; None without one
    torn: int = 0  # how many of its packs are damaged
    ref: str | None = None  # what stands for its ledger ref
    remains: Path | None = None  # a private view of the objects it still holds
    view: Path | None = None  # the one of the source, or that same one
    pin: PinnedGenesis | None = None
    kept: frozenset[str] = frozenset()  # the commits that the new repository will hold
    rebuilt: Path | None = None  # the new repository


@dataclass(frozen=True)
class PreparedRecovery:
    """A recovery record the human gate would sign now (Phase H HR15), and what that human is shown: the message to
    sign, the qualification report itself and the account of it in ``showing``."""

    record: dict[str, Any]
    message: bytes
    report: bytes
    showing: dict[str, Any]
    source: Source | None  # with the commit resolved
    scope: bytes | None = None  # the sets that must hold it, where its chain alone does not give them (HR24)


@dataclass
class Admission:
    home: AdmissionHome
    ledger_id: str
    trees: TreeSource
    incarnation_id: str = field(default_factory=lambda: secrets.token_hex(16))
    #: the observed product repository the composition root supplies, from which an absorption imports ``obs``
    #: (§8.6; plan step 6a); without one, a moved head halts Admission, as before
    product: Path | None = None
    #: tests only (reading F53, F3): a declared non-``FILE`` witness id mapped to a fixture witness, a directory read
    #: and written as a file witness or a file-witness object, so ``TEAM`` and ``HARDENED`` quorums run; the
    #: composition root never passes it
    fixture_witnesses: Mapping[str, Path | FileWitness] = field(default_factory=dict)
    #: the commit-graph reader publication classification needs (§22.2; reading F119): the composition root sets it
    #: over the ledger repository; unset, a publication not ``obs`` itself is ``UNKNOWN``
    ancestry: Callable[[str, str], bool | None] | None = None
    #: the product repository's parent reader (gate-lift plan §4.6, L4a): ``REF_REBASE_IDENTITY``'s filter; unset, the
    #: guard computes the spec for every submitted transformation (the integration design I5)
    parents: Callable[[str], tuple[str, ...] | None] | None = None
    #: the composition root's entry policy (reading F1, F120): a reason to refuse a request before validation, or
    #: None; on the real shadow ledger it is ``shadow_boundary`` with its refusals logged in operator state
    entry_policy: Callable[[Any], str | None] | None = None
    #: the publisher (gate-lift plan §4.9, L7a; the integration design I9): tests and explicit scratch compositions only,
    #: never the production composition root (R109); unset, Admission reads no live ref and publishes nothing, and
    #: ``obs`` is its caller's. Composed, ``admit`` reads the live ref ``L`` itself (R93) and runs §22.3's procedure
    #: (R101); its scratch repository is then the product repository Admission imports from, and a graph reader
    #: (``ancestry``) is required
    publisher: Any = None
    #: H5R7's observed branch, only on the lifecycle command. It cannot publish or choose a different observation.
    observed_head: Callable[[], str | None] | None = field(default=None, kw_only=True)
    #: the ledger repository's own tree reader the composition root supplies (L7c's checks, K1): what R116's check on a
    #: null-``obs`` recovery entry reads, so recovery needs only the replica and the witnesses (§22.1, §22.4); unset,
    #: that check reads ``trees`` where a tree is needed at all (an equivalence or a readback; a records-only ledger
    #: needs none)
    retained_trees: TreeSource | None = None
    #: tests only (Phase G plan GR9): lifecycle kinds outside Phase F's set this Admission admits, each also one of
    #: ``OPT_IN_LIFECYCLE``; no production composition passes it, so they stay refused on every real ledger
    lifecycle_kinds: frozenset[str] = field(default=frozenset(), kw_only=True)
    fixture_offers: bool = field(default=False, kw_only=True)
    #: the readers of another repository, which the composition root supplies: a chain is judged in one before it takes
    #: the place of a lost or damaged replica (Phase H HR31); unset, such a replica stays refused
    readers: Readers | None = field(default=None, kw_only=True)
    #: is given what :meth:`_damage_shown` says, before anything of such a replica is replaced
    tell: Callable[[Mapping[str, Any]], None] = field(default=lambda shown: None, kw_only=True)

    def __post_init__(self) -> None:
        self.home.check(self.ledger_id)
        self.repository = self.home.ledger_repository(self.ledger_id)
        self._key: HostKey | None = None  # the one ``_signing`` holds
        self.queue: list[Mapping[str, Any]] = []
        self._writing: int | None = None  # the writer's lock, while this instance holds it (Phase H HR6)
        #: every retirement evidence any look of this instance read: a later look that misses it loosens nothing, for
        #: a retirement is never undone (C-RET, "anything read during the attempt"; HR12)
        self._retirement: dict[bytes, dict[str, Any]] = {}
        self._view: Path | None = None  # a named source's, while it is open: chains are looked up there too (HR28)
        self._lost: _Damaged | None = None
        #: what :meth:`_damage_shown` said of the replica that was replaced last, for the command's report
        self.damage: dict[str, Any] | None = None
        #: a chain, the verdict on it, and the answers, the mark and the pin that gave it (:meth:`qualification`; H4R1)
        self._answers: tuple[Any, Any, tuple[Any, ...]] = (None, None, ())
        self._noticed = False  # whether this start has looked for witnesses that lack a change's notice (HR21)
        #: the qualification report the last ``LEDGER_LOSS`` or ``FORK_RESOLUTION`` was prepared from or judged on
        self.judged_report: bytes | None = None
        self._held_history: tuple[Any, History] | None = None
        self._one: OneRequest | None = None  # validate's decision of the principal's one-request path (R120, R121)
        if self.publisher is not None:
            if self.ancestry is None:  # every foreign L would be undecidable while an effect is pending (R100)
                raise ValueError("a publisher is composed with the ledger repository's graph reader (R100, R101)")
            # one product repository: the live ref's commits, F_k and C_n are imported from where they are written
            scratch = Path(self.publisher.scratch)
            if self.product is None:
                self.product = scratch
            elif Path(self.product).resolve() != scratch.resolve():
                raise ValueError("Admission's product repository is its publisher's scratch repository (R94, R95)")
        self._resumed()

    # -- the Admission key (§23.2, §25.2; Phase H H7R1) --------------------------------------------------------------

    def signer(self, told: str = NOTHING_SIGNED) -> HostKey:
        """The Admission host key, read from its file now, unless ``_signing`` holds one. It is asked for only where
        something will be signed, and never made here. One that is not usable refuses with ``told``, what is true at
        that moment, and then the case."""

        if self._key is not None:
            return self._key
        pin = self._pinned()
        if pin is not None:  # the keys of this ledger's chain too: a chain with another genesis is not this ledger's
            known: Iterable[str] = pin.keys
        else:
            chain = self.chain()
            known = host_keys(chain) if chain.genesis is not None else ()
        try:
            return signing_key(self.home, self.ledger_id, known)
        except KeyUnusable as why:
            raise KeyUnusable(why.case, told) from None

    @property
    def key(self) -> HostKey:
        """:meth:`signer`, before the ledger ref moves. Each use reads the file again."""

        return self.signer()

    @contextlib.contextmanager
    def _signing(self, told: str = NOTHING_SIGNED) -> Iterator[None]:
        """One loaded key for everything inside, whatever happens to its file meanwhile, and none kept afterwards."""

        before, self._key = self._key, self.signer(told)
        try:
            yield
        finally:
            self._key = before

    # -- the queue (§8.2) ---------------------------------------------------------------------------------------

    def submit(self, request: Mapping[str, Any]) -> None:
        request = without_request_id(request)
        self._entry(request)  # before any queue (F120)
        self.queue.append(request)

    def _entry(self, request: Any) -> None:
        reason = self.entry_policy(request) if self.entry_policy is not None else None
        if reason is not None:
            raise BoundaryRefused(reason)

    def order(self) -> list[Mapping[str, Any]]:
        """Arrival order, except that a request carrying only never-lost records is never delayed behind one that
        may need revalidation (catalogue §8.2): a stable partition keeps arrival order within each class."""

        def only_never_lost(request: Mapping[str, Any]) -> bool:
            records = request.get("records") if isinstance(request, Mapping) else None
            return bool(records) and isinstance(records, list) and not request.get("candidates") \
                and all(isinstance(r, Mapping) and never_lost(r) for r in records)

        return sorted(self.queue, key=lambda r: 0 if only_never_lost(r) else 1)

    def process(self, obs: str | None = None) -> list[Decision]:
        """Decide every queued request in order; each leaves the queue as it is taken, so one request's fault
        never blocks the next (§8.2: FIFO bounds starvation). ``obs`` is the caller's only without a publisher (R93)."""

        decisions = []
        for request in self.order():
            # by identity: comparing two deep bodies would exhaust the stack
            self.queue = [queued for queued in self.queue if queued is not request]
            try:
                decisions.append(self.admit(request, obs))
            except (AdmissionHalted, PublicationWaiting, Undecidable):
                # it has no decision here: the next attempt finds its entry by its id, or revalidates it at the next
                # head (§8.3 step 9), once the takeover wait has run (R102) or the graph can answer (R100: never a
                # conclusion)
                self.queue.insert(0, request)
                raise
        return decisions

    # -- the held head ------------------------------------------------------------------------------------------

    def chain(self):
        try:
            return read_chain(self.repository, self.ledger_id)
        except OSError as why:
            raise AdmissionHalted(f"the ledger cannot be read: {why}") from None

    @staticmethod
    def expected_head(entries: Iterable[LedgerEntry], trees: TreeSource | None = None,
                      ancestry: Callable[[str, str], bool | None] | None = None) -> str:
        """The integration head the last entry left, read from ``History``'s fold (``derivation.history.fold_head``;
        gate-lift plan §4.9, R100), never a duplicate of it: an accepted admission's admitted commit, an absorption's
        observed head (or its fence commit), else the genesis baseline (step 6a), after "``E`` becomes ``obs``" for an
        accepted equivalent publication (§22.2). Where that question cannot be decided (no graph reader, a graph
        that cannot answer, an unreadable tree) it raises, as derivation does."""

        return fold_expected_head([e.entry for e in entries], trees, ancestry)

    def _expected(self, entries: Iterable[LedgerEntry]) -> str:
        """``expected_head`` with this Admission's tree and graph readers."""

        return self.expected_head(entries, self.trees, self.ancestry)

    def absorb(self, entries: list[LedgerEntry], obs: str, *, for_request: bool = False) -> None:
        """Append an absorption of the observed head ``obs`` (catalogue §8.6, §8.3 step 9), its commits imported so
        the entry keeps them reachable, for a composition with no publisher (the observe-only pass included). Halts
        instead when there is no product repository to read, while the ledger holds a corrupt entry (§5.7; gate-lift
        plan R116), or when ``obs`` is the base ``B_n`` of a pending publication effect: §22.3's procedure fences
        there and never absorbs ``B_n`` plainly (R101, check D4). That replaces reading F39's halt on any pending
        effect: an absorption of any other ``obs`` is the procedure's own fourth branch (§22.3: "anything else ->
        append an absorption of L"). With a publisher composed it is refused (``ValueError``): Admission reads the
        live ref itself, and every absorption is the procedure's (R93, R101; built at L7c, reached by real
        integrations since L7e)."""

        if self.publisher is not None:  # the live ref is read by Admission itself, never the caller's (R93)
            raise ValueError("composed with a publisher, absorptions are the procedure's (R93, R101)")
        if not is_commit(obs):  # validated before any Git call (Manual §25.4; review c06f5be N1)
            raise AdmissionHalted(f"the observed head {obs!r} is no commit identity")
        if self.product is None:
            raise AdmissionHalted(f"the observed head {obs} is not the expected head and no product repository is read")
        support = derive(self.chain(), self.trees, ancestry=self.ancestry, parents=self.parents)
        self._halt_if_corrupt(support.s.h)
        self._absorb(entries, obs, support, for_request=for_request)

    def _absorb(self, entries: list[LedgerEntry], obs: str, support: Any, *, for_request: bool = False) -> Any:
        """``absorb`` once the ledger's derivation ``support`` is known not corrupt."""

        pending = pending_effect(support.s.h)
        if pending is not None and obs == pending.base:
            raise AdmissionHalted(f"the observed head is B_n of the pending publication effect at {pending.position}: "
                                  f"§22.3 fences it, never a plain absorption (R101)")
        self.signer()  # before anything is imported (Phase H H7R1)
        self._observed(obs)
        head = entries[-1]
        entry = {"ledger_id": self.ledger_id, "position": head.entry["position"] + 1, "schema": active_schema(entries), "prev": head.digest,
                 "entry_kind": "ABSORPTION", "host_key_id": self.key.key_id, "incarnation_id": self.incarnation_id,
                 "obs": obs, "absorption": {"fence": None}, "admission": None, "lifecycle": None, "records": []}
        problems = entry_violations(entry)
        if problems:
            raise EntryInvalid(f"the absorption of {obs} would not verify: {problems}")
        self.commit(entry, head, referenced=[obs], observed=obs, for_request=for_request)
        return None

    # -- the publisher's procedure (catalogue §22.3-§22.4; the integration design I9; gate-lift plan §4.9, L7c) ----

    def _observe(self) -> str:
        """``L``, the live integration ref (R93). A ref that cannot be read halts Admission (§22.4: appends stop)."""

        try:
            if self.publisher is not None:
                return self.publisher.read_ref()
            live = self.observed_head()
            if live is None:
                raise AdmissionHalted("the observed branch no longer resolves to a commit")
            return live
        except (PublicationFailed, PublishRefused) as why:
            raise AdmissionHalted(f"the integration ref cannot be read (§22.4; R101): {why}") from None

    def _swap(self, position: int, base: str, target: str) -> None:
        """The publisher's compare-and-swap ``base -> target`` for the effect at ``position``. A lost swap is an
        attempt; a Git failure halts Admission and is never one (R101, check N4)."""

        try:
            self.publisher.compare_and_swap(position, base, target)
        except (PublicationFailed, PublishRefused) as why:
            raise AdmissionHalted(f"the integration ref could not be moved (§22.4; R101): {why}") from None

    def _published(self, position: int, effect: tuple[str, str] | None) -> None:
        """R101's run immediately after Admission's own entry at ``position`` is admitted: when it has a publication
        effect, compare-and-swap it (this incarnation is its publisher and has not attempted it), then read ``L``
        again. Any wait is left to the next reconcile (check N11)."""

        if self.publisher is None or effect is None or position in self.publisher.attempted:
            return
        self._swap(position, *effect)
        self._observe()

    def opted(self, kind: str) -> bool:
        """Whether this composition opted into an ``OPT_IN_LIFECYCLE`` kind; no production composition does."""

        return kind in self.lifecycle_kinds and kind in OPT_IN_LIFECYCLE

    def _retain(self, commits: Iterable[str]) -> list[str]:
        """R95/R117 retention: import referenced commits and pass them as ``referenced`` at the append. Observed
        heads are imported before validation/trial read the ledger's graph; admitted result candidates are
        imported after the record decisions. Also retains an equivalent ``obs`` and ``F_k``, an integrating
        request's ``C_n`` (``_integration_commit``) and its frame's rerun commits (``_rerun_commits``; L7d)."""

        commits = list(dict.fromkeys(commits))
        for commit in commits:
            if not is_commit(commit):  # validated before any Git call (Manual §25.4)
                raise AdmissionHalted(f"the observed head {commit!r} is no commit identity")
        if not commits:
            return commits
        if self.product is None:
            raise AdmissionHalted(f"{commits[0]} needs retention and no product repository is read")
        try:
            import_commits(self.repository, self.product, commits, home=self.home.root)  # gated (GR58)
        except AppendFailed as why:
            raise AdmissionHalted(f"{', '.join(commits)} could not be imported from the product repository: {why}") \
                from None
        return commits

    @staticmethod
    def _unrepresentable(obs: str, why: UnrepresentablePath) -> AdmissionHalted:
        return AdmissionHalted(f"the observed head {obs} has a file, link or submodule whose path SSDS cannot "
                               f"represent ({why}). Nothing is appended. Work goes on at a new commit on the same "
                               "branch that renames or removes it (§8.6)")

    def _refusal(self, obs: str, otherwise: Exception) -> Exception:
        """Why the observed head ``obs``, refused already, is refused: ``otherwise``, unless its tree is read and holds
        a path the content model cannot represent, which every refusal of such a head names (§8.6, Amendment A25)."""

        try:
            self.signer()  # before anything is imported (Phase H H7R1)
            self._retain([obs])
            self.trees(obs)
        except UnrepresentablePath as why:
            return self._unrepresentable(obs, why)
        except Exception:  # not read: the refusal holds either way
            pass
        return otherwise

    def _observed(self, obs: str) -> None:
        """Import the observed head ``obs`` and read its tree at once, before any entry names it. A head with a file,
        link or submodule whose path the content model cannot represent is not absorbed (§8.6, Amendment A25; Phase H
        H6R7), and nothing is concluded from a tree that cannot be read (R100)."""

        self._retain([obs])
        self._readable(obs)

    def _readable(self, obs: str) -> None:
        """``_observed`` for a head that is imported already."""

        try:
            self.trees(obs)
        except UnrepresentablePath as why:
            raise self._unrepresentable(obs, why) from None
        except ValueError as why:
            raise AdmissionHalted(f"the tree of the observed head {obs} cannot be read, and nothing is appended: "
                                  f"{why}") from None

    def _integration_commit(self, request: Any, support: Any, obs: str) -> list[str]:
        """R95's materializing for an accepted integrating request, before its entry is built and appended: at the
        reconciled head ``B_n = obs``, ``icommit(X, B_n)`` for the one submitted ``X`` with the request's candidate
        (the integration design I5, I6 (2); R96). Returns the commits written and retained. R95 has ``C_n`` exist
        before validation because a step-2 check reads ``trees(C_n)``; validation reads that tree from the spec
        (``integration_frame_at``) and the trial from its overlay, so writing it once the request is accepted keeps
        that order's meaning while no refused, still-gated or unauthenticated request writes anything or halts
        Admission (the review of 58079dcd, note 2).

        - **empty** (``C_n = B_n``) and **unmoved** (``C_n = C``): nothing is written. An accepted integration
          retains the unmoved ``C`` as an explicit parent again (R95), even when result admission already retained
          it (R117); a rejected integration names no effect;
        - **merge**: ``C_n`` is materialized by the composed publisher behind ``refs/ssds/integration/<hex id(Y)>``
          (accepting the Dispatcher's existing ref of the same value) and imported. **Without a publisher composed**
          nothing can write ``C_n`` (Admission's writer is the publisher's, R94), so Admission halts and appends
          nothing, the accepted request kept queued (§22.4: fail closed), even where the Dispatcher's rerun writer may
          already hold the object. Its only recovery is composing the publisher: no timer or ledger event bounds it.

        Nothing is done where validation refuses without a commit: no single submitted ``X``, an integrated
        enactment, no spec (a conflict), an adopting merge (``SCHEMA_UNSUPPORTED`` until A12), several candidates or
        an adoption."""

        candidates = request.get("candidates") if isinstance(request, Mapping) else None
        if not isinstance(candidates, list) or len(candidates) != 1 or not isinstance(candidates[0], str) \
                or request.get("adopted_deltas"):
            return []
        s = support.s
        found = submitted_with(candidates[0], s)
        if len(found) != 1 or s.enactment(found[0]) in s.integrated:
            return []
        x = transformation_of(s, found[0])
        spec = icommit_spec(x, obs, self.trees, s.h.manifest_path, self.ledger_id) if x is not None else None
        if spec is None or spec.branch != "merge" or x.adopts:
            return []
        if self.publisher is None:
            raise AdmissionHalted(f"the integration of {x.id} at {obs} is the merge branch: its C_n {spec.commit} is "
                                  f"written only by the composed publisher, and none is composed (R94, R95): "
                                  f"Admission appends nothing")
        y = integration_target(s.h, obs, x)
        try:
            written = self.publisher.materialize(spec, "integration/" + y.id.removeprefix("sha256:"))
        except (PublicationFailed, PublishRefused) as why:
            raise AdmissionHalted(f"the integration commit could not be written (§22.4; R95): {why}") from None
        return self._retain([written])

    @staticmethod
    def _rerun_commits(s: Any, x: str) -> list[str]:
        """The commits the frame's realizations name (the integration design I8: "the ledger's entry commit lists
        ``C_n`` and the rerun trees among its parents"; R95): each admitted ``REALIZATION``'s execution tree and each
        ``CHECK_EXECUTION``'s candidate whose frame is one of ``X``'s enactment (``X`` or a rebase of it), so replay
        reaches them once the product's isolated refs are removed."""

        out = []
        for kind in ("REALIZATION", "CHECK_EXECUTION"):
            for rid in s.of_kind(kind):
                record = s.record(rid)
                if not in_enactment_frame(s, record.get("frame"), x):
                    continue
                if kind == "REALIZATION":
                    commit = ((record.get("fields") or {}).get("execution") or {}).get("tree")
                else:
                    commit = (record.get("target") or {}).get("candidate")
                if is_commit(commit):
                    out.append(commit)
        return out

    def _history(self, chain) -> History:
        """The S0 history of ``chain`` with this Admission's readers, shared within one attempt."""

        if self._held_history is None or self._held_history[0] is not chain:
            self._held_history = (chain, History(chain, self.trees, ancestry=self.ancestry, parents=self.parents))
        return self._held_history[1]

    def _observation(self, history: History, obs: str) -> bool:
        """R100 at Admission's sites (step 9's acceptance, ``admit_lifecycle``'s observed-head check, the trial
        entries): whether ``obs`` is acceptable as the next entry's observation after ``history``'s last position,
        by ``publication.accepts``: ``E``, or an equivalent publication, equal to ``obs``, of the latest pending
        admission effect. Where that question exists, ``obs`` is imported into the ledger repository first (R95),
        since the decision reads its graph. Where it cannot be decided this raises ``Undecidable`` and appends
        nothing, as derivation does (never a conclusion)."""

        expected, pending = history.expectation(history.last)
        if obs == expected:
            return True
        if pending is not None:
            self._retain([obs])
        answer = publication_accepts(history, obs)
        if answer is None:
            undecided = f"whether {obs} is an equivalent publication cannot be decided (§22.2; R100)"
            try:
                self._readable(obs)
            except AdmissionHalted:
                raise
            except Exception as why:  # the reader gave no answer
                raise Undecidable(f"{undecided}: {why}") from None
            raise Undecidable(undecided)
        return answer

    def _halt_if_corrupt(self, history: History) -> None:
        """R116's Admission half (§5.7): nothing is appended while derivation at the held head reports a corrupt
        position (``derivation.corrupt_from``, ``Consequences.corrupt_from``'s owner), on every append path, before
        validation. It reads the S0 history alone."""

        corrupt = corrupt_from(history, history.last)
        if corrupt is not None:
            raise AdmissionHalted(f"INTEGRITY_HALT from position {corrupt}: a corrupt entry (§5.7; gate-lift plan "
                                  f"R116): Admission appends nothing")

    def _reconcile(self, chain, entries: list[LedgerEntry], support: Any, obs: Any, *, for_request: bool = False) -> Any:
        """I6 (1) and §8.3 step 9, the reconcile at the start of an attempt: ``obs`` (with a publisher, ``L`` read now,
        R93) is accepted when it is ``E`` or an accepted equivalent publication (R100), and returned; otherwise an
        entry is appended (``None``) and the attempt starts again, as it does when nothing is (``_ObservationMoved``).

        On the latest pending publication effect ``n`` (or a fence ``k``: ``F_k`` for ``C_n``) it is §22.3's procedure
        (R101), in its order:

        - ``L = B_n``, this incarnation is the effect's publisher (its entry names this incarnation) and has not
          attempted it: compare-and-swap ``B_n -> C_n``, mark it attempted, read ``L`` again;
        - ``L = B_n`` otherwise: after the takeover wait (R102; ``PublicationWaiting`` until then), a fencing
          absorption; without a publisher, no fence can be written, and Admission halts (no plain absorption of
          ``B_n``, check D4);
        - ``L = C_n``, or an equivalent publication equal to ``L`` (never for a fence effect: ``accepts`` has no
          equivalence question after a fence): the next entry carries ``obs = L``;
        - anything else: an absorption of ``L``."""

        s = support.s
        pending = pending_effect(s.h)
        if self.publisher is not None:
            obs = self._observe()
            if self.publisher.collection_only:
                if obs != s.h.head(s.n) or not self._observation(s.h, obs):
                    raise AdmissionHalted("the fixture integration branch differs from the qualified ledger head")
                return obs  # collection may observe the exact published head, never reconcile a moved branch
        while True:
            if pending is not None and obs == pending.base:
                if self.publisher is None:
                    raise AdmissionHalted(f"the observed head is B_n of the pending publication effect at "
                                          f"{pending.position}: §22.3 fences it, and no publisher is composed (R101)")
                mine = entries[pending.position].entry.get("incarnation_id") == self.incarnation_id
                if mine and pending.position not in self.publisher.attempted:
                    self._swap(pending.position, pending.base, pending.target)
                    obs = self._observe()
                    continue
                if not self.publisher.takeover_due(pending.position, s.policy.takeover_wait_seconds):
                    raise PublicationWaiting(f"the publication effect at {pending.position} is pending at B_n; this "
                                             f"incarnation fences it after the takeover wait (§22.3; R102)")
                return self._fence(entries, pending, for_request=for_request)
            if self._observation(s.h, obs):
                return obs
            if self.publisher is None:
                self.absorb(entries, obs, for_request=for_request)
                return None
            return self._absorb(entries, obs, support, for_request=for_request)

    def reconcile(self, obs: str | None = None) -> str:
        """Accept the observed head through §22.3 without serving a request (H5R7)."""

        if self.publisher is not None and obs is not None:
            raise ValueError("composed with a publisher, Admission reads the live integration ref itself (R93)")
        lost = absorbed = moved = 0
        while lost < _CAS_ATTEMPTS and absorbed < _CAS_ATTEMPTS and moved < _CAS_ATTEMPTS:
            try:
                if self.observed_head is not None and self._observe() != obs:
                    raise AdmissionHalted("the observed branch moved: run preparation again")
                chain = self.held_head()
                support = derive(chain, self.trees, ancestry=self.ancestry, parents=self.parents)
                self._halt_if_corrupt(support.s.h)
                found = self._reconcile(chain, chain.entries, support, obs)
            except AppendRefused as why:
                lost += 1
                if lost == _CAS_ATTEMPTS:
                    raise AdmissionHalted(f"the head was not reconciled after {lost} attempts: {why}") from None
                continue
            except _ObservationMoved:
                if self.publisher is None:
                    raise
                moved += 1
                continue
            if isinstance(found, str):
                if self.observed_head is not None and self._observe() != found:
                    raise AdmissionHalted("the observed branch moved: run preparation again")
                return found
            absorbed += 1
        raise AdmissionHalted("the ledger kept moving while the head was reconciled (§21.3)")

    def _fence(self, entries: list[LedgerEntry], pending: PendingEffect, *, for_request: bool = False) -> Any:
        """§22.3's fencing absorption ``k`` of ``n`` (the integration design I10): ``obs = B_n`` and the fence section
        ``{base: B_n, fence_commit: F_k}``, ``F_k = fence_spec(ledger_id, n, k, B_n)`` materialized behind
        ``refs/ssds/fence/<hex>`` and imported into the ledger repository before ``k`` is appended (R95). A fence of a
        fence's base fences the original ``n`` (L6's R77), so ``F_k``'s message names ``n``. ``k`` follows the held
        head, so a lost ledger compare-and-swap recomputes ``F_k`` at the next attempt. Once ``k`` is admitted, its
        own publisher compare-and-swaps ``B_n -> F_k`` (R101)."""

        head = entries[-1]
        k = head.entry["position"] + 1
        spec = fence_spec(self.ledger_id, pending.admission, k, pending.base, self.trees)
        if spec is None:
            raise AdmissionHalted(f"no fence commit can be written on {pending.base} (R42, R115)")
        self.signer()  # before the commit is written and imported (Phase H H7R1)
        try:
            fence = self.publisher.materialize(spec, "fence/" + spec.commit)
        except (PublicationFailed, PublishRefused) as why:
            raise AdmissionHalted(f"the fence commit could not be written (§22.4; R101): {why}") from None
        referenced = self._retain([fence])
        entry = {"ledger_id": self.ledger_id, "position": k, "schema": active_schema(entries), "prev": head.digest,
                 "entry_kind": "ABSORPTION", "host_key_id": self.key.key_id, "incarnation_id": self.incarnation_id,
                 "obs": pending.base, "absorption": {"fence": {"base": pending.base, "fence_commit": fence}},
                 "admission": None, "lifecycle": None, "records": []}
        problems = entry_violations(entry)
        if problems:
            raise EntryInvalid(f"the fencing absorption of {pending.base} would not verify: {problems}")
        appended = self.commit(entry, head, referenced=referenced, observed=pending.base, for_request=for_request)
        self._published(appended.position, (pending.base, fence))
        return None

    @staticmethod
    def recorded(entries: Iterable[LedgerEntry], rid: str) -> LedgerEntry | None:
        return next((e for e in entries if e.entry["entry_kind"] == "ADMISSION"
                     and e.entry["admission"]["request_id"] == rid), None)

    # -- the commit point (catalogue §21.3, §22.4, §23.3-§23.4; plan step 6b) -------------------------------------

    def _files(self, witnesses: Iterable[WitnessSpec]) -> dict[WitnessSpec, FileWitness | GitWitness]:
        """The ones of ``witnesses`` this host reaches: each ``FILE`` or ``GIT`` witness at its location, and before that
        a fixture witness a test maps, by its whole ``WitnessSpec`` or its identifier (F53). Any other is unreachable here
        and answers nothing (F3). A process that moves a witness's ref keeps the writer's lock (Phase H H3R13)."""

        files = {}
        for w in witnesses:
            fixture = self.fixture_witnesses.get(w, self.fixture_witnesses.get(w.id)) if w.kind != "FILE" else None
            if fixture is None:
                found = witness_object(w, () if self._writing is None else (self._writing,))
            else:
                found = fixture if isinstance(fixture, FileWitness) else FileWitness(Path(fixture))
            if found is not None:
                files[w] = found
        return files

    def _ask(self, chain, witnesses: Iterable[WitnessSpec], pin: PinnedGenesis | None) -> tuple[dict[WitnessSpec, Any], ...]:
        """What each of ``witnesses`` reports about ``chain`` (None when it does not respond), the statement it holds,
        and the files for which it gave no report (H7R3). A statement that :func:`currentness` would take, by the same
        keys, is kept before the next witness is asked: a later read that fails does not lose it."""

        witnesses = list(witnesses)
        files = self._files(witnesses)
        keys = host_keys(chain) if readable_ledger(chain, pin) else pin.keys if pin is not None else {}
        reports = {w: files[w].read(self.ledger_id) if w in files else None for w in witnesses}
        statements: dict[WitnessSpec, Any] = {}
        for w in witnesses:
            statements[w] = files[w].statement(self.ledger_id) if w in files else None
            self._keep(statements_shown({w: statements[w]}, self.ledger_id, keys))
        return reports, statements, {w: file.unread for w, file in files.items()}

    def _keep(self, evidence: Iterable[dict[str, Any]]) -> None:
        for item in evidence:
            self._retirement.setdefault(canonical_json(item), item)

    @contextlib.contextmanager
    def _refusing(self, trial: Qualification | None = None) -> Iterator[None]:
        """What a recovery request does before its append: once something read shows the ledger retired, that is what
        refuses it, with the ``trial`` made, whatever fails afterwards. With nothing shown the failure stands (HR12)."""

        try:
            yield
        except RetirementRefused:
            raise
        except Exception as why:
            if not self._retirement:
                raise
            raise RetirementRefused(tuple(self._retirement.values()), trial) from why

    def _pinned(self) -> PinnedGenesis | None:
        if self._lost is not None:
            return self._lost.pin
        try:
            return self.home.pinned(self.ledger_id)
        except StateRefused as why:
            raise AdmissionHalted(str(why)) from None

    @contextlib.contextmanager
    def _writer(self) -> Iterator[bool]:
        """The writer's lock (Phase H HR6, S-14), over every write that can admit something. The outermost operation
        takes it and what it calls runs inside; the value says whether it was taken here, so that whatever was read
        before is read again. A wait that ends without it halts. A replacement of the repository that a crash interrupted
        is settled first (HR31)."""

        if self._writing is not None:
            yield False
            return
        held = self.home.writer(self.ledger_id)
        try:
            self._writing = held.__enter__()
        except (OSError, HomeRefused) as why:
            raise AdmissionHalted(f"no writer's lock: {why}") from None
        try:
            try:
                settle_replacement(self.repository)
            except (OSError, AppendFailed) as why:
                raise AdmissionHalted("an interrupted replacement of the ledger's repository cannot be settled: "
                                      f"{why}") from None
            yield True
        finally:
            self._writing = None
            held.__exit__(None, None, None)

    def _resumed(self) -> None:
        """What every start and request looks at first: whether a crash left a replacement of the repository (HR31)."""

        if replacing(self.repository):
            with self._writer():
                pass

    def _mark(self) -> HighWaterMark | None:
        try:
            return self.home.high_water(self.ledger_id).get()
        except StateRefused as why:
            raise AdmissionHalted(str(why)) from None

    @contextlib.contextmanager
    def _moving(self, seen: Any, observed: str | None, fresh: WitnessModel | None = None,
                source: Source | None = None) -> Iterator[tuple[int, int]]:
        """Both locks while the ledger ref moves, for the process that moves it. After the last wait, and before the
        move: a mark ``seen`` must still be the stored one. A publisher or H5R7's observing command reads the live
        integration ref again, and it must still be ``observed`` (R93's second read, §22.1)."""

        assert self._writing is not None
        with self.home.high_water(self.ledger_id).moving(self._writing) as locks:
            if seen is not _STORED and self._mark() != seen:
                raise _MarkMoved("the high-water mark moved after the evidence was read")
            if (observed is not None and (self.publisher is not None or self.observed_head is not None)
                    and (live := self._observe()) != observed):
                raise _ObservationMoved("the live integration ref moved before the append (R93): nothing is appended",
                                        live)
            problems = self._unfit(fresh, source)
            if problems:
                raise AdmissionHalted(f"nothing is appended: {'; '.join(problems)}")
            yield locks

    def _settled(self, chain=None) -> tuple[Any, Qualification, HighWaterMark | None]:
        """The chain, its qualification and the mark they leave, read again until neither the ref nor the mark moved
        meanwhile, a current head kept as the mark (Phase H HR6); after a bounded number of readings Admission halts. A
        ``chain`` the caller has just read is qualified first."""

        for _ in range(SETTLE_ATTEMPTS):
            seen = self._mark()
            chain = chain or self.chain()
            held = self.qualification(chain, seen=seen)
            try:
                read, verdict, answers = self._answers
                if read is not chain or verdict is not held:
                    answers = {}, {}, seen, None
                reports, statements, _, pin = answers
                kept = self.home.settle(self.ledger_id, chain, seen, held, trust_roots, reports, statements, pin)
                if kept:
                    if isinstance(kept, IncidentVerdict):
                        held = replace(held, incident=kept)
                        self._answers = chain, held, answers
                    return chain, held, HighWaterMark(held.head, held.head_digest) if held.current else seen
            except (HomeRefused, OSError) as why:
                raise AdmissionHalted(f"the qualified head cannot be kept: {why}") from None
            chain = None
        raise AdmissionHalted("the ledger kept moving while it was read (§23.4)")

    def qualification(self, chain, *, seen: Any = _STORED) -> Qualification:
        """The ledger's qualification (§23.4), with the stored high-water mark or the one ``seen``. What it was read
        from is kept with it, for :meth:`_unfinished`."""

        pin = self._pinned()
        if readable_ledger(chain, pin):
            self._keep(entries_shown([chain]))
        reports, statements, _ = self._ask(chain, asked(chain, pin), pin)
        mark = self._mark() if seen is _STORED else seen
        held = currentness(chain, reports, statements, mark, pin=pin)
        self._answers = chain, held, (reports, statements, mark, pin)
        return held

    def _verdict(self, chain) -> Qualification:
        """The checkpoint rules' verdict alone, beneath any retirement (Phase H HR9)."""

        reports, *_ = self._ask(chain, lineage_witnesses(chain), self._pinned())
        return qualify_segments(chain, reports, host_keys(chain), self._mark())

    # -- what one look shows (Phase H HR9 to HR13; ``loss.Reading``) ------------------------------------------------

    def reading(self, chain, witnesses: Iterable[WitnessSpec] = (), beside: Iterable[Any] = (), *,
                trial: bool = False, follow: bool = False) -> Reading:
        """What the responses of every segment's witnesses, and of ``witnesses`` beside them, and the mark show about
        ``chain``, whose genesis is readable. ``beside`` are other chains of this ledger already read whole. The chain
        that a checkpoint names is looked up in the ledger's own repository, and in a source while it is open; like any
        other it is cut at its first faulty place (HR28). In a ``trial`` the chain's last entry is no evidence of a
        retirement: it is the one that is tried. To ``follow`` is to ask the witnesses of every set that this look then
        leads to as well, until it leads to no other (HR22)."""

        beside = tuple(beside)
        self._keep(entries_shown([replace(chain, entries=chain.entries[:-1]) if trial else chain, *beside]))
        reports: dict[WitnessSpec, Any] = {}
        statements: dict[WitnessSpec, Any] = {}
        unread: dict[WitnessSpec, Any] = {}
        seen: dict[str, Any] = {}
        lost = self._lost

        def side(commit: str) -> Any:
            if commit not in seen:
                found = self._evidence(chain, commit)
                if found is None and self._view is not None:  # the content it retains is checked once it is imported
                    found = self._side(chain, commit, self._view)
                if found is None and lost is not None and lost.remains is not None:
                    found = self._side(chain, commit, lost.remains)
                seen[commit] = found
            return seen[commit]

        def kept(commit: str) -> Any:
            return side(commit) if commit in lost.kept else None

        waiting = dict.fromkeys((*lineage_witnesses(chain), *witnesses))
        while True:  # each witness is asked once
            for known, answers in zip((reports, statements, unread), self._ask(chain, waiting, self._pinned()),
                                      strict=True):
                known.update(answers)
            found = Reading(chain, reports, statements, self._mark(), side, self._was_judged, beside, unread,
                            None if lost is None else kept)
            waiting = dict.fromkeys(w for m in (Reach(found).reached if follow else ()) for w in m.witnesses
                                    if w not in reports)
            if not waiting:
                break
        self._keep(entries_shown(side.chain for side in found.sides))
        return found

    def _side(self, chain, commit: str, repository: Path) -> Any:
        """The chain ending at ``commit`` in ``repository``, where it is there, verifies and begins with ``chain``'s
        genesis; else None."""

        try:
            found = read_chain(repository, self.ledger_id, commit) if is_commit(commit) else None
        except (ChainRejected, OSError):
            return None
        return found if found is not None and found.entries[0].digest == chain.entries[0].digest else None

    def _evidence(self, chain, commit: str) -> Any:
        """:meth:`_side` in the ledger's own repository, cut at its first faulty place (Phase H HR28). It is only evidence
        beside ``chain``, so a check that cannot decide stops nothing: it counts as faulty from its first own entry on, and
        is marked as undecided, for that is no fault that was found (HR34)."""

        found = self._side(chain, commit, self.repository)
        if found is None:
            return None
        try:
            return self._cut("the chain of a head in evidence", found)
        except AdmissionHalted as why:
            found, shared = _halted(found), {e.digest for e in chain.entries[: chain.readable_through + 1]}
            own = next((e.position for e in found.entries if e.digest not in shared), len(found.entries))
            if own <= found.readable_through:
                found = replace(found, halt=own, halt_reasons=(str(why),))
            return Checked(**vars(found), decided=False)

    def _unretired(self, chain, witnesses: Iterable[WitnessSpec] = (), trial: Qualification | None = None,
                   follow: bool = False) -> Reading:
        """The recovery gate's one question (Phase H HR12; C-RET): nothing read shows the ledger retired, in this look
        or in an earlier one of this instance. Any evidence refuses every recovery kind, with the ``trial``'s own
        verdict kept apart where there is one. A chain that is not this ledger's, or whose genesis cannot be read,
        takes no recovery either (C-H1/H2), nor does any while a file at a witness asked cannot be read (H7R3). What a record
        is prepared from or judged on is the look returned here."""

        with self._refusing(trial):
            if not readable_ledger(chain, self._pinned()):
                raise AdmissionHalted("no readable genesis of this ledger: every recovery kind is refused (C-H1/H2; "
                                      "HR12)")
            reading = self.reading(chain, witnesses, follow=follow)
        if self._retirement:
            raise RetirementRefused(tuple(self._retirement.values()), trial)
        self._whole_look(reading)
        return reading

    @staticmethod
    def _whole_look(reading: Reading) -> None:
        """Refuse a recovery request whose look met a file at a witness that could not be read or judged (Phase H H7R3).
        A retirement that was read refuses it first (HR12)."""

        if reading.unjudged:
            raise AdmissionHalted(_UNREAD.format("; ".join(reading.unjudged)))

    def _prepared(self) -> Reading:
        """What a recovery record is prepared from. Preparation writes nothing, except that a retirement at the chain's
        end is completed before it refuses (C-RET *Completion*); the refusal then shows what that read, too."""

        with self._refusing():
            chain = self.chain()
            with self._finishing(chain):
                return self._unretired(chain, follow=True)

    @contextlib.contextmanager
    def _finishing(self, chain=None) -> Iterator[None]:
        """A recovery request refused for a retirement completes the one at the end of the replica's ``chain`` (read
        then, if not given) first (C-RET *Completion*), and the refusal shows what that read, too."""

        try:
            yield
        except RetirementRefused as why:
            if self._lost is not None:  # nothing in place can be completed
                raise
            with self._refusing(why.trial):
                chain = chain or self.chain()
                if chain.entries and _retiring(chain.entries[-1]):
                    self._finish_retirement(*self._settled())
            raise RetirementRefused(tuple(self._retirement.values()), why.trial) from why.__cause__

    def _wanted(self, kind: str, reading: Reading, lost: Iterable[WitnessModel] = (), witnesses: Any = None,
                replica: Any = None, stated: Iterable[tuple[int, str]] = ()) -> Wanted:
        """What a recovery record of ``kind`` over ``reading``, a look that was followed, must be (HR22, HR24).
        ``witnesses`` is the set it names, ``lost`` are those it states lost and ``stated`` the entries it states
        unreadable (HR29), and ``replica`` is the chain another side is chosen over (HR14)."""

        self._continues(reading)
        wanted = Wanted(kind, Reach(reading, lost, stated=stated), self.trees, witnesses, replica)
        self.judged_report = wanted.report
        problems = wanted.reach.problems(kind)
        if problems:
            raise AdmissionHalted(f"no {kind} is judged on what was read (§23.8; HR22): {'; '.join(problems)}")
        return wanted

    def _continues(self, reading: Reading, unsigned: str = "") -> None:
        """Nothing follows an unfinished recovery record (§23.8; Phase H HR21): the next one would settle it without the
        sets it had to reach. ``unsigned`` is what a start just found that could not complete it for want of a key. And
        none is appended in place on a chain with a faulty entry (HR28), or made where a chain at hand has one of a newer
        version (:meth:`_judgeable`)."""

        self._judgeable(reading)
        if reading.chain.readable_through < len(reading.chain.entries) - 1:
            raise AdmissionHalted(self._cut_short(reading))
        last = reading.unfinished
        if last is not None:
            raise AdmissionHalted(f"the {last.lifecycle['kind']} at {last.position} is not shown admitted, and nothing "
                                  "follows an unfinished recovery record (§23.8): an ordinary start completes it where "
                                  f"what is read allows that{unsigned}. {self._way_back(reading)}")

    def _judgeable(self, reading: Reading) -> None:
        """No recovery and no restore is made over an entry of a newer version, wherever a chain at hand has it, past a
        halt included: it would sign away what another SSDS reads (§3.6; Phase H HR28)."""

        if reading.newer is not None:
            chain = reading.chain
            raise AdmissionHalted((f"the replica {_fault(chain)}, and " if chain.halt is not None else "")
                                  + _NEWER.format(reading.newer))

    def _cut(self, name: str, chain) -> Any:
        """``chain`` halted at its first faulty place, whichever check finds that: the reader's own, R116's over the
        ledger's retained content, or an entry of a version that is not in force there (Phase H HR28). A check that
        cannot decide refuses. What is returned is marked as checked (HR34)."""

        chain = _halted(chain)
        if chain.readable_through >= 0:
            history = self._retained_history(chain)
            try:
                corrupt = corrupt_from(history, history.last)
            except (LookupError, ValueError, OSError) as why:
                raise AdmissionHalted(f"whether {name} holds a corrupt entry cannot be checked (R116): {why}") from None
            if corrupt is not None:
                chain = replace(chain, halt=corrupt, halt_reasons=("a corrupt entry (R116)",))
        return Checked(**vars(chain))

    def _cut_short(self, reading: Reading) -> str:
        """Why nothing is appended in place on a chain with a faulty entry, and the step back that goes on from before
        it (Phase H HR28, HR30)."""

        return f"the replica {_fault(_halted(reading.chain))}, and no record follows it there. {self._way_back(reading)}"

    def _way_back(self, reading: Reading) -> str:
        """How to go on from before the unfinished recovery records at the chain's end, or beneath its first faulty entry
        (HR25, HR26, HR28): what a step back would be judged on is read for it, for other sets may show more than those
        asked so far. A retirement seen by then refuses instead: no recovery is open (HR12)."""

        chain = _halted(reading.chain)
        look = self.reading(replace(chain, entries=chain.entries[: reading.kept.position + 1], halt=None, halt_reasons=()),
                            witnesses_named(chain), (chain,), follow=True)
        kind = look.takes
        if self._retirement:
            raise RetirementRefused(tuple(self._retirement.values()))
        if look.unjudged:
            return _UNREAD.format("; ".join(look.unjudged))
        return ("Otherwise step back from it: ssds admission recover "
                f"{kind} --ledger {self.ledger_id} --head {reading.kept.commit} --actor <the human who signs>"
                + (" --witnesses <the new set>" if kind == "WITNESS_SET_REDESIGNATION" else ""))

    def prepare_loss(self, witnesses: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """The fields of a ``LEDGER_LOSS`` the human gate would sign now: what the operator puts in the record. A
        ``FORK_RESOLUTION``'s are its ``abandoned`` alone (reading F58). With ``witnesses``, a loss that names that set:
        the one in force, or a new one, asked here as a redesignation's is (HR19)."""

        named, given = witnesses is not None, {"kind": "LEDGER_LOSS", "fields": {"controls": {"witnesses": witnesses}}}
        self._scan(given, self.chain, named)
        reading = self._prepared()
        wanted = self._wanted("LEDGER_LOSS", reading, (), witnesses)
        self._scan({**given, "fields": wanted.fields}, lambda: reading.chain, named)
        self._proposed(reading, wanted, [] if witnesses is None else controls_problems(
            wanted.fields["controls"], wanted.evidence["controls"], reading.declared, self.home.root))
        return wanted.fields

    def _proposed(self, reading: Reading, wanted: Wanted, problems: list[str], source: Source | None = None) -> None:
        """Refuse a set that may not be proposed now: it has ``problems``, or it is a new one and is unfit."""

        if not problems and wanted.new is not None:
            self._unretired(reading.chain, wanted.new.witnesses)  # a retirement it holds refuses: no mere leftover (HR12)
            problems = self._unfit(wanted.new, source)
        if problems:
            raise EntryInvalid(f"the witness set cannot be changed so: {'; '.join(problems)}")

    def _extended(self, chain, entry: Mapping[str, Any], objects: Mapping[str, bytes] | None = None,
                  replaced: str | None = None):
        """``chain`` extended by ``entry`` with the ``objects`` stored beside it, sealed as the append will seal it, and
        with the head ``replaced`` where it is appended over another side."""

        entry_json, signature, digest = seal(entry, self.key)
        placeholder = "0" * 40  # the commit is not yet made; qualification reads digests
        parents = () if replaced is None else (chain.entries[chain.readable_through].commit, replaced)
        return replace(chain, entries=chain.entries[: chain.readable_through + 1] + (LedgerEntry(
            entry["position"], placeholder, parents, dict(entry), entry_json, signature, digest, dict(objects or {})),))

    def _checkpoint(self, chain, entry: LedgerEntry) -> Checkpoint:
        """This host's checkpoint of ``chain``'s ``entry``, with its notice where it has one (HR17); its signature is
        deterministic, so the same one is rebuilt."""

        key = self.key
        body = checkpoint_body(self.ledger_id, entry.position, entry.digest, entry.commit, key.key_id)
        return Checkpoint(**body, signature=key.sign(checkpoint_message(body)).hex(),
                          notice=Notice.of(entry) if entry.position in noticed(chain) else None)

    def _look(self, chain, models: Iterable[WitnessModel], completing: bool = False) -> Reading:
        """What is read around a write of ``chain``'s last entry, ``models`` included (HR20). What a recovery record may
        leave behind rests on every count (HR13); any other entry goes to one set, and only that one is asked, but where
        a start is ``completing`` it: then all is read that :meth:`qualification` reads (H4R1)."""

        last, witnesses = chain.entries[-1], [w for model in models for w in model.witnesses]
        if is_recovery(last):
            return self.reading(chain, witnesses, self._replaced(chain, last) or ())
        if completing:
            self.qualification(chain)
            reports, statements, mark, _ = self._answers[2]
            return Reading(chain, reports, statements, mark, lambda commit: None)
        files = self._files(witnesses)
        return Reading(chain, {w: files[w].read(self.ledger_id) if w in files else None for w in witnesses}, {}, None,
                       lambda commit: None)

    def trial_qualification(self, chain) -> tuple[Qualification, list[str]]:
        """The trial of a recovery append (readings F51, F61): what ``chain`` would read once its last entry's checkpoint
        is held by every witness this host can write among the sets that must hold it, and why it could not be written so
        (HR20). Under each of those sets in turn it reads ``QUALIFIED`` at the entry, and no head there stops it. A set
        the record excuses cannot give that reading: every one of its witnesses that answers is writable instead."""

        last, written = chain.entries[-1], stages(chain, chain.entries[-1].position)
        if not written:
            return Qualification("UNQUALIFIED"), ["a set that must hold it cannot be read"]
        scope = scope_of(last) if is_recovery(last) else None
        models = [stage.model for stage in written] + list(scope.lost if scope is not None else ())
        reading = self.reading(chain, [w for model in models for w in model.witnesses], self._replaced(chain, last) or (),
                               trial=True)
        files, extra = self._files(w for stage in written for w in stage.model.witnesses), self._checkpoint(chain, last)
        writable = {w for w, file in files.items() if w in reading.held and _writable(file, self.ledger_id)}
        reports = {w: [*cps, extra] if w in writable else cps for w, cps in reading.reports.items()}
        verdict = qualify_segments(chain, {w: reports[w] for w in lineage_witnesses(chain)}, reading.keys, reading.mark)
        problems = reading.unjudged + (self._outgrown(chain, reading) if is_recovery(last) else [])
        for i, stage in enumerate(written):
            model = stage.model
            name, answer = f"the set {[w.id for w in model.witnesses]}", [w for w in model.witnesses if w in reading.held]
            stopping = reading.stopping(last, reading.heads_at(model.witnesses))
            if stopping:
                problems.append(f"{name} holds {stopping}, which the entry conflicts with and may not leave behind")
            if len(answer) < model.r:
                if not stage.excused:
                    problems.append(f"{name} gives {len(answer)} of the {model.r} answers it needs, and the record does "
                                    "not say so")
                elif not writable.issuperset(answer):
                    problems.append(f"{name}: a witness that answers cannot be written")
            elif i < len(written) - 1:
                held = qualify(chain, {w.id: reports[w] for w in model.witnesses}, model, reading.keys, reading.mark)
                if not _settles(held, last.position):
                    problems.append(f"{name}, which is reachable, would not hold it: {held.state} at {held.head}; it is "
                                    "admitted under both, the set it replaces and the new one (§23.8)")
        return verdict, problems

    def _outgrown(self, chain, reading: Reading) -> list[str]:
        """Why the recovery record at ``chain``'s end no longer names the sets that must hold it, by what is read now
        (HR21, HR22): one it states lost answers, or another one must hold it."""

        last = chain.entries[-1]
        scope, named = scope_of(last), [stage.model for stage in stages(chain, last.position)]
        named += scope.lost if scope is not None else ()
        before = reading.before_last(self._replaced(chain, last) or ())
        return ["a set it states lost gives its read quorum"] * reading.returned(scope) \
            + Reach(before, *((scope.lost, named, scope.unreadable) if scope is not None else ((), named))).beyond(named)

    def _unfit(self, model: WitnessModel | None, source: Source | None = None) -> list[str]:
        """Why a new set cannot be put in force now (HR19), as :func:`unfit` says; nor may it reach into the ``source``
        that the operator named, which may have no ref that tells it (Phase H H3R9)."""

        if model is None:
            return []
        return unfit(model, self._files(model.witnesses), self.ledger_id, self.home.root) \
            + ([] if source is None or source.path is None else reaching(model, "the source", source.path))

    def _notice_bytes(self, chain) -> int:
        """The bytes of the notices that ``chain``'s last entry can leave in this home, one at each witness kept there: the
        estimate of its append counts them (HR20)."""

        last, home = chain.entries[-1], self.home.root.resolve()
        if last.position not in noticed(chain):
            return 0
        return len(Notice.of(last).encode()) * len({w for stage in stages(chain, last.position) for w in stage.model.witnesses
                                                    if w.kind == "FILE" and Path(w.location).resolve().is_relative_to(home)})

    def prepare_redesignation(self, witnesses: Mapping[str, Any]) -> tuple[dict[str, Any], list[dict[str, str]]]:
        """The fields and ``refs`` of a ``WITNESS_SET_REDESIGNATION`` to ``witnesses`` the human gate would sign now
        (reading F60): continuing from the replica's last readable entry, naming the report under ``UNQUALIFIED``."""

        self._scan({"kind": "WITNESS_SET_REDESIGNATION", "fields": {"witnesses": witnesses}}, self.chain)
        reading = self._prepared()
        wanted = self._wanted("WITNESS_SET_REDESIGNATION", reading, (), witnesses)
        self._proposed(reading, wanted, new_model(witnesses, wanted.evidence["controls"]["witnesses"], reading.declared,
                                                  self.home.root)[1])
        return wanted.fields, wanted.refs

    @staticmethod
    def host_keys(chain) -> dict[str, str]:
        return host_keys(chain)

    def held_head(self, *, request: str | None = None):
        """The chain at a qualified head with no provisional entry: Admission appends nothing when the ledger is
        ``UNQUALIFIED``, ``ROLLBACK`` or ``FORK`` (§23.4). What a crash of this host interrupted is completed first
        (:meth:`_completed`); a request a completed entry decided is then found by its identity."""

        self._resumed()
        chain, held, _ = self._completed(*self._settled())
        if self._ends_retired(chain):
            # a held LINEAGE_RETIREMENT is the ledger's last entry: its statement's publication is completed, also when
            # readers already read RETIRED from one copy, and nothing is appended after it (§24.2; F45; HR11)
            self.publish_retirement(chain)
            raise AdmissionHalted(f"the ledger is RETIRED (retired at {chain.entries[-1].position}, §24.2): Admission "
                                  "appends nothing")
        if not held.current or held.provisional is not None:
            raise AdmissionHalted(f"the ledger is {held.state} at {held.head}, provisional {held.provisional} (§23.4)"
                                  + _lacking(held) + self._unsigned(chain, held) + self._stopped(chain))
        if any(_retiring(e) for e in chain.entries[: held.head + 1]):
            raise AdmissionHalted(f"the ledger is retired at {held.head} (§24.2): Admission appends nothing")
        if request is not None and self.recorded(chain.entries, request) is None:
            self._halt_for_incident(held.incident)
        return chain

    def _unsigned(self, chain, held: Qualification) -> str:
        """What a halt adds where this host could not complete the chain's last entry for want of a usable key (Phase H
        H7R1): by the reader's verdict, as every message is."""

        last = self._unfinished(chain, held, reader=True)
        if last is not None:
            try:
                self.signer(_UNHELD.format(last.position))
            except KeyUnusable as why:
                return "" if self.reading(chain).shown(last.position) else f". {why}"
        return ""

    def _stopped(self, chain) -> str:
        """What a halted start adds: for a genesis, where every witness that answers holds nothing or its checkpoint alone
        and one holds nothing, when its command may be given again (H4R2; H3R11), or, with a pin or a mark, which refuse
        that command, what else can be done; each ``FILE`` witness that must hold the chain's last entry and may not be
        mounted (H3R8), and the step back where the chain ends in a recovery record that it could not complete (HR26).
        With a step back it names no new set, which is refused there."""

        if not chain.entries or chain.halt is not None or not readable_ledger(chain, self._pinned()):
            return ""
        back = ""
        if is_recovery(chain.entries[-1]) and chain.unreadable is None:
            reading = self.reading(chain)
            if reading.unjudged:  # no step back is taken before these are readable (H7R3)
                back = f". {_UNREAD.format('; '.join(reading.unjudged))}"
            elif reading.unfinished is not None:
                back = f". {self._way_back(reading)}"
        files, unwritten = self._files(w for stage in stages(chain, chain.readable_through) if not stage.excused
                                       for w in stage.model.witnesses), ""
        if len(chain.entries) == 1:
            first = Checkpoint(self.ledger_id, 0, chain.entries[0].digest, chain.entries[0].commit, "", "").name
            held = [kept_for_ledger(names) for file in files.values()
                    if (names := file.names(self.ledger_id)) is not None]
            if [] in held and all(names in ([], [first]) for names in held):
                unwritten = (f". {_UNWRITTEN if len(files) == 1 else _UNWRITTEN_SET}"
                             if self._pinned() is None and self._mark() is None else
                             ". If a witness is lost, a person names a new set with `recover`")
        return unwritten + "".join(
                       f". The witness {w.id!r} has no folder {file.directory(self.ledger_id)}: its medium may not be "
                       "mounted: mount it and start again. Do not make this folder"
                       + ("" if back else ". If the witness is lost, a person names a new set with `recover`")
                       for w, file in files.items() if w.kind == "FILE" and file.unmounted(self.ledger_id)) + back

    # -- completing what a crash interrupted (Manual §22.4, §23.8; C-RET *Completion*; Phase H HR11) ----------------

    def _completed(self, chain, held: Qualification, mark: HighWaterMark | None) -> tuple[Any, Qualification, Any]:
        """``chain``, its qualification and the mark, once the missing checkpoints of what this host appended last are
        written, where :meth:`_completable` allows it, and once every witness that needs a change's notice has it
        (:meth:`_noticing`); nothing is appended. The completion is a write: it runs under the writer's lock, on what is
        read once the lock is held (Phase H HR6), and with one key loaded there. One that does not succeed, as without a
        usable key (H7R1), leaves the ledger as it reads, and the caller judges that."""

        if self._completable(chain, held) is not None:
            with self._writer() as taken:
                if taken:
                    chain, held, mark = self._settled()
                with contextlib.suppress(KeyUnusable), self._signing():
                    entry = self._completable(chain, held)
                    if entry is not None:
                        self.distribute(entry, chain, completing=not (is_recovery(entry) or _retiring(entry)))
                        chain, held, mark = self._settled()
        return self._noticing(chain, held, mark)

    def _noticing(self, chain, held: Qualification, mark: HighWaterMark | None) -> tuple[Any, Qualification, Any]:
        """Once in a start: give a change that is shown admitted to every witness that needs its notice (Phase H HR21),
        under the writer's lock. It decides nothing; a write that fails is tried again at the next start."""

        if self._noticed or len(segments(chain)) < 2 or chain.halt is not None or chain.unreadable is not None \
                or not readable_ledger(chain, self._pinned()):
            return chain, held, mark
        self._noticed = True
        if self._unnoticed(chain):
            with self._writer() as taken:
                if taken:
                    chain, held, mark = self._settled()
                for witness, checkpoint in self._unnoticed(chain):
                    with contextlib.suppress(OSError, ValueError, AppendFailed):
                        write_checkpoint(witness, checkpoint)
                chain, held, mark = self._settled()
        return chain, held, mark

    def _unnoticed(self, chain) -> list[tuple[FileWitness | GitWitness, Checkpoint]]:
        """Which witness lacks which change that is shown admitted: one of its old set that answers, the notice or both;
        one of its new set only the notice of a checkpoint it holds, for one that lost its checkpoint is a lost witness,
        which the human gate decides. What another host signed is copied from a witness of the same set. None where a
        retirement was read, or the retained content is corrupt or cannot be checked, or there is no usable key."""

        with contextlib.suppress(KeyUnusable), self._signing():
            return self._lacking_notice(chain)
        return []

    def _lacking_notice(self, chain) -> list[tuple[FileWitness | GitWitness, Checkpoint]]:
        reading, found, out = self.reading(chain), segments(chain), []
        for (_, old), (start, new) in zip(found, found[1:], strict=False):
            if not reading.shown(start):
                continue
            entry, holding = chain.entries[start], reading.holding(start)
            for model in (old, new):
                witnesses = [w for w in (model.witnesses if model is not None else ()) if w in reading.held]
                source = self._checkpoint(chain, entry) if entry.entry["host_key_id"] == self.key.key_id else next(
                    (c for w in witnesses if w in holding for c in reading.held[w]
                     if (c.position, c.entry_digest) == (start, entry.digest) and c.noted(reading.keys)), None)
                lacking = [w for w in witnesses if w not in holding and (model is old or any(
                    (c.position, c.entry_digest) == (start, entry.digest) for c in reading.held[w]))]
                files = self._files(lacking)
                out += [(files[w], source) for w in lacking] if source is not None else []
        return [] if self._retirement or out and self._corrupt(chain) else out

    def _completable(self, chain, held: Qualification, *, reader: bool = False) -> LedgerEntry | None:
        """The entry whose missing checkpoints this host writes now, or None: only the last entry of a chain of this
        ledger, its admission settling what lies beneath it (§22.4), and only one of this host's own, with no halt, no
        unreadable entry, no earlier retirement and no corrupt entry (R116). Whether there is a usable key, and it signed
        the entry, is asked first (Phase H H7R1). Once a retirement statement was read, nothing but the retirement is
        completed; that is asked last, so that every look made here counts. It is

        1. an ordinary entry that is provisional, or that :meth:`_entry_interrupted` finds partly held (H4R1), unless
           ``reader``: a preparation goes by the reader's verdict alone, so that the human gate stays open where no
           start can complete the entry; or
        2. a retirement not yet held, when the trial with its checkpoint holds it and no statement names another one; or
        3. a recovery record, when :meth:`_record_interrupted` says so."""

        last = self._unfinished(chain, held, reader=reader)
        if last is None:
            return None
        with contextlib.suppress(KeyUnusable), self._signing():
            if last.entry["host_key_id"] != self.key.key_id:
                return None
            interrupted = self._retirement_interrupted(chain) if _retiring(last) else \
                self._record_interrupted(chain, held.current and held.provisional == last.position) \
                if is_recovery(last) else not held.current or held.provisional == last.position
            if not interrupted or self._corrupt(chain):
                return None
            stated = any("statement" in e for e in self._retirement.values())
            return None if stated and not _retiring(last) else last
        return None

    def _unfinished(self, chain, held: Qualification, *, reader: bool = False) -> LedgerEntry | None:
        """The chain's last entry, where by its kind and by ``held`` some of its checkpoints may still have to be
        written. An ordinary one that is partly held is judged on the answers that gave ``held``, and on no others; not
        for a ``reader``."""

        if not chain.entries or chain.halt is not None or chain.unreadable is not None:
            return None
        last, pending = chain.entries[-1], held.provisional if held.current else None
        if pending is None and not _retiring(last) and (held.current or not is_recovery(last)):
            read, verdict, answers = self._answers
            if held.current or reader or read is not chain or verdict is not held \
                    or not self._entry_interrupted(chain, *answers):
                return None
        if any(_retiring(e) for e in chain.entries[:-1]) or not readable_ledger(chain, self._pinned()):
            return None
        return last

    def _entry_interrupted(self, chain, reports: Mapping[WitnessSpec, Any], statements: Mapping[WitnessSpec, Any],
                           mark: HighWaterMark | None, pin: PinnedGenesis | None) -> bool:
        """Whether an ordinary entry at the chain's end, which one look does not show admitted, is held back by nothing
        but its own missing checkpoints (Phase H H4R1; SD-432): the same look with only the checkpoints of its exact
        position and digest left out is ``QUALIFIED`` at the entry before it, with it provisional. A silent witness stays
        silent, and a genesis has no entry before it. That second verdict decides this and nothing else: no reader, no
        message and no other gate is given it."""

        last = chain.entries[-1]
        held = currentness(chain, reports, statements, mark, pin=pin)
        if held.current and held.head == last.position:
            return False
        without = {w: None if cps is None else [c for c in cps if not (
            c.position == last.position and c.entry_digest == last.digest)] for w, cps in reports.items()}
        held = currentness(chain, without, statements, mark, pin=pin)
        return held.current and held.provisional == last.position

    def _retirement_interrupted(self, chain) -> bool:
        """HR11's case 2, for the ``LINEAGE_RETIREMENT`` at the chain's end: not held, and held once every witness this
        host can write holds its checkpoint; no statement read names another retirement."""

        last = chain.entries[-1]
        if self._ends_retired(chain):
            return False
        own = retirement_body(self.ledger_id, last)
        return self._would_settle(chain) and all(e.get("statement", own) == own for e in self._retirement.values())

    def _would_settle(self, chain) -> bool:
        verdict, problems = self.trial_qualification(chain)
        return not problems and _settles(verdict, chain.entries[-1].position)

    def _record_interrupted(self, chain, provisional: bool) -> bool:
        """HR11's cases 1 and 3 as HR21 leaves them, for the recovery record at the chain's end; ``provisional``: the
        ledger is current and reads it as the head's one successor. Every set that must hold it gives its read quorum,
        unless the record excuses that one, no file at a witness is left unjudged (H7R3), and no unfinished recovery
        record lies beneath it. Then:

        - a change of witness set, in whatever state the ledger reads: it is not shown admitted, no head in evidence on
          the chain before it stops it, a loss still names every one of them, and the trial holds it;
        - a loss that is provisional; and a resolution, while :meth:`Reading.resolution_stands`;
        - a loss or a resolution that is not: the mark is not at it, today's evidence, read on the chain before it,
          still allows it, and the trial holds it.

        But for a provisional loss or resolution, no chain read holds a retirement either."""

        last, written = chain.entries[-1], stages(chain, chain.entries[-1].position)
        replaced, scope = self._replaced(chain, last), scope_of(last)
        if replaced is None or not written:
            return False
        reading = self.reading(chain, [w for s in (scope.sets if scope is not None else ()) for w in s.witnesses], replaced)
        before, beneath = reading.before_last(replaced), chain.entries[-2]
        if reading.unjudged or before.newer is not None \
                or is_recovery(beneath) and not before.finished(beneath.position) \
                or any(reading.answers(s.model) < s.model.r and not s.excused for s in written) \
                or self._outgrown(chain, reading):
            return False
        kind, judged = last.lifecycle["kind"], self._was_judged(last)
        if last.position in {start for start, _ in segments(chain)[1:]}:
            return not reading.shown(last.position) \
                and not before.stopping(last, [(n["position"], n["digest"]) for n in before.named]) \
                and (kind != "LEDGER_LOSS" or before.record_stands(last.lifecycle, judged)) \
                and self._would_settle(chain) and not self._retirement
        if provisional:
            return kind == "LEDGER_LOSS" or reading.resolution_stands(last.lifecycle["fields"]["abandoned"], judged)
        if reading.mark is not None and reading.mark.entry_digest == last.digest:
            return False  # an entry that was admitted here and is no longer held is a lost witness: the human gate's
        return before.record_stands(last.lifecycle, judged) and self._would_settle(chain) and not self._retirement

    def _replaced(self, chain, entry: LedgerEntry) -> tuple[Any, ...] | None:
        """The side ``entry`` was appended over, read again from its commit's second parent (HR14): one chain, or none
        where the entry has no such parent, as every record appended in place. None when that parent is missing, cannot
        be read or is no chain of this ledger: what was abandoned cannot be judged again, so nothing is completed."""

        if not is_recovery(entry) or len(entry.parents) < 2:
            return ()
        side = self._evidence(chain, entry.parents[1])
        return None if side is None else (side,)

    def _was_judged(self, entry: LedgerEntry) -> bool:
        """Whether this gate noted that it judged the ``FORK_RESOLUTION`` of ``entry``, after the same entry and over
        the same heads (HR11). A note that cannot be read, or that says anything else, is none."""

        record = entry.lifecycle or {}
        if record.get("kind") != "FORK_RESOLUTION":
            return False
        try:
            return self.home.judged(self.ledger_id, record["id"]).read_bytes() == \
                _judgment(record, entry.entry["prev"])
        except (OSError, HomeRefused):
            return False

    def _corrupt(self, chain) -> bool:
        """R116's check over the ledger's retained content, before a completion; one that cannot decide stops it too."""

        history = self._retained_history(chain)
        try:
            return corrupt_from(history, history.last) is not None
        except (LookupError, ValueError, OSError):
            return True

    def _retained_history(self, chain) -> History:
        """The S0 history a null-obs entry is judged on: the ledger repository's retained trees where they are composed,
        and then no product parent reader, whose absence reaches the same answer by computing every spec (I5; L7c's
        re-check, Codex M2)."""

        retained = self.retained_trees is not None
        return History(chain, self.retained_trees if retained else self.trees, ancestry=self.ancestry,
                       parents=None if retained else self.parents)

    # -- the retirement's statement (§24.2; F45; HR11) --------------------------------------------------------------

    def _ends_retired(self, chain) -> bool:
        """Whether the chain ends in a ``LINEAGE_RETIREMENT`` the checkpoint rules hold."""

        return bool(chain.entries) and _retiring(chain.entries[-1]) and chain.halt is None \
            and chain.unreadable is None and readable_ledger(chain, self._pinned()) \
            and _settles(self._verdict(chain), chain.entries[-1].position)

    def _finish_retirement(self, chain, held: Qualification, mark: HighWaterMark | None) -> None:
        """Before a recovery request is refused: complete the retirement at the chain's end as far as it goes."""

        chain, _, _ = self._completed(chain, held, mark)
        if self._ends_retired(chain):
            with contextlib.suppress(AdmissionHalted):  # the refusal follows either way
                self.publish_retirement(chain)

    def publish_retirement(self, chain) -> None:
        """Publish the statement of ``chain``'s last entry, its held ``LINEAGE_RETIREMENT``. It is complete when ``q_a``
        distinct witnesses of the set in force there hold an authentic statement with the same body, whoever signed it;
        a copy at an earlier set's witness never counts, and one copy anywhere already makes readers read ``RETIRED``.
        Until then it is written to every witness of every segment this host reaches, Admission halts, and the next
        start resumes. Under the writer's lock: if it is taken here, the chain is read again first (Phase H HR6). The key
        is loaded for it, also right after the retirement's own append, and only where a copy is missing (H7R1)."""

        with self._writer() as taken:
            if taken:
                last = chain.entries[-1].digest
                chain, held, _ = self._settled()
                if not self._ends_retired(chain) or chain.entries[-1].digest != last:
                    raise AdmissionHalted(f"the ledger moved before its retirement was published: {held.state} at "
                                          f"{held.head} (§24.2)")
            last = chain.entries[-1]
            if self._published_at_quorum(chain, retirement_body(self.ledger_id, last)):
                return
            statement = retirement_statement(self.signer(
                f"The retirement at {last.position} is admitted. Its statement is not yet at enough witnesses; nothing "
                "more was signed."), self.ledger_id, last)
            if self._corrupt(chain):  # as before a checkpoint is completed, for a retirement already held too (HR11)
                raise AdmissionHalted("the retirement is admitted, but the retained content is corrupt or cannot be "
                                      "checked (R116): its statement is not written")
            for witness in self._files(lineage_witnesses(chain)).values():
                try:
                    if witness.names(self.ledger_id) is not None:  # no write makes a witness answer (HR20)
                        write_retirement(witness, statement)
                except (OSError, AppendFailed):
                    continue  # a witness holding another file holds nothing of this statement
            if not self._published_at_quorum(chain, statement.body):
                raise AdmissionHalted("the retirement is admitted but its statement is not yet held by q_a witnesses "
                                      "(§24.2)")

    def _published_at_quorum(self, chain, body: Mapping[str, Any]) -> bool:
        model, keys = loss_in_force(chain), host_keys(chain)
        _, statements, _ = self._ask(chain, model.witnesses, self._pinned())
        return sum(1 for s in statements.values() if retires(s, self.ledger_id, keys) and s.body == body) >= model.q_a

    def distribute(self, appended: LedgerEntry, chain=None, *, completing: bool = False) -> None:
        """Write ``appended``, the last entry, to the sets that must hold it, as :meth:`_distribute` says. Only under the
        writer's lock, and only for an entry of the chain read since it was taken (Phase H HR6, S-14). ``completing``: a
        start completes an ordinary entry (H4R1)."""

        with self._writer() as taken:
            if taken or chain is None:
                chain = self.chain()
            position = appended.entry["position"]
            if not (position < len(chain.entries) and chain.entries[position].digest == appended.digest):
                raise AdmissionHalted(f"entry {position} is no longer in the ledger: its checkpoint is not written")
            with self._signing(_UNHELD.format(position)):
                self._distribute(appended, replace(chain, entries=chain.entries[: position + 1]), completing)

    def _distribute(self, appended: LedgerEntry, chain, completing: bool = False) -> None:
        """Write the checkpoint of ``chain``'s last entry, with its notice where it has one, to one set after another
        (:func:`stages`; Phase H HR20). Each set is read before its first write, and each but the last again after its
        writes; the next one gets nothing until that reading shows that this one holds the entry, and no head that stops
        it. What the last set holds is read by the caller. Only a witness that answered is written, and one that fails
        holds nothing. A retirement that one of these looks is the first to show stops it too (HR12), and so does a set
        that the record states lost and that answers by then (HR21), and, for a recovery record, a file at a witness
        that cannot be read (H7R3). What is not reached stays provisional.

        Where a start is ``completing`` an ordinary entry, the look before the first write is a full one, and
        :meth:`_entry_interrupted` is asked again of it: witnesses may have lost since what they held (H4R1)."""

        if appended.entry["host_key_id"] != self.key.key_id:
            raise AdmissionHalted("a provisional entry appended under another host key: its checkpoint is that key's (§22.4)")
        written, checkpoint = stages(chain, appended.position), self._checkpoint(chain, appended)
        if not written:
            return
        known, scope = set(self._retirement), scope_of(appended) if is_recovery(appended) else None
        models = [stage.model for stage in written] + list(scope.lost if scope is not None else ())
        look = self._look(chain, models, completing)
        if completing and not self._entry_interrupted(chain, *self._answers[2]):
            return
        for i, stage in enumerate(written):
            witnesses = sorted(stage.model.witnesses, key=lambda w: (w.id, w.kind, w.location))
            if look.stopping(appended, look.heads_at(witnesses)) or set(self._retirement) - known \
                    or look.returned(scope) or look.unjudged:
                return
            for w, witness in self._files(w for w in witnesses if w in look.held).items():
                try:
                    write_checkpoint(witness, checkpoint)
                except (OSError, ValueError, AppendFailed):
                    continue  # one holding another file of that name holds nothing of this entry; the quorum decides
            if i == len(written) - 1:
                return
            look = self._look(chain, models)
            answer, holding = [w for w in witnesses if w in look.held], look.holding(appended.position)
            if stage.excused and len(answer) < stage.model.r:
                met = holding.issuperset(answer)
            else:
                met = len(holding.intersection(witnesses)) >= stage.model.q_a
            if not met or look.stopping(appended, look.heads_at(witnesses)):
                return

    def commit(self, entry: Mapping[str, Any], head: LedgerEntry, objects: Mapping[str, bytes] | None = None,
               referenced: Iterable[str] = (), *, observed: str | None = None, evidence: Any = _STORED,
               judged: Mapping[str, Any] | None = None, replaced: str | None = None,
               fresh: WitnessModel | None = None, source: Source | None = None, notices: int = 0,
               placing: Callable[[Callable[[], Any]], Any] | None = None, for_request: bool = False) -> Any:
        """Append ``entry`` by the ledger's single-ref compare-and-swap (§21.3; a loss raises ``AppendRefused``),
        distribute its checkpoint, and report it only once a witness quorum holds it, raising the high-water mark
        (§22.4: "only then is the request reported admitted"). An entry not yet held stays provisional: Admission
        halts, and the next start completes its distribution before deciding anything.

        Before the append begins, the memory ceiling is checked and the disk gate taken, for the entry, its objects
        and a 64 KB margin for its checkpoints and completion writes (Phase G GR57, GR58); from the append until this
        returns no memory check fires, so a resource stop never strands a provisional entry (RN3).

        From the last look at the ledger to the mark it holds the writer's lock (Phase H HR6). An ordinary entry is
        appended only if the ledger still qualifies, with nothing provisional, at ``head``, the one it was decided at:
        a moved ledger raises ``AppendRefused``, and one that no longer qualifies halts, even with the ref back at
        ``head``. A recovery's caller has held the lock since it read its evidence, and ``evidence`` is the mark that
        was read with it: if that mark moved, nothing is appended (``_MarkMoved``). ``observed`` is the integration head
        the entry records: if the live one is another by then, nothing is appended (``_ObservationMoved``).

        A failed Git that left the ref where it was halts with nothing appended. Once the ref has moved, the chain is
        read again and must hold this very entry before any witness is written, and whatever fails until this returns
        halts and says that the entry is appended (H9R5).

        ``judged`` is a ``FORK_RESOLUTION`` this gate has just judged: its note is written before the append (HR11).
        ``replaced`` is the replica's head where ``head`` ends another side: the ref moves from it (HR14). ``fresh`` is
        the new set the entry puts in force: it is asked again after the last wait, whether it answers and holds nothing
        (HR19), and lies apart from the ``source`` that was named. ``notices`` are the bytes of the notices the entry
        leaves in this home. ``placing`` is given where a new repository holds the entry already: it puts that one in
        the ledger's place, after the note (HR31).

        One key is loaded once the lock is held and the ledger found where it was. It must be the one the entry names,
        and it alone signs all that this call signs, whatever happens to its file meanwhile (H7R1)."""

        resources.check_memory(self.home.root)
        self._appending(entry, objects, notices)
        with self._writer():
            kind = entry["entry_kind"]
            passes = (kind == "ABSORPTION" and not for_request
                      or kind == "LIFECYCLE" and (entry.get("lifecycle") or {}).get("kind") in _INCIDENT_LIFECYCLES)
            assert passes or evidence is _STORED, "only incident-halt exceptions take recovery paths"
            if evidence is _STORED:
                _, verdict = self._still_held(head)
                if not passes:
                    self._halt_for_incident(verdict)
            with self._signing(), resources.suppressed():
                if entry["host_key_id"] != self.key.key_id:
                    raise KeyUnusable(f"The entry was made for key {entry['host_key_id']}, and the file of the Admission "
                                      f"key of {self.ledger_id}, {self.home.admission_key(self.ledger_id)}, now holds "
                                      f"{self.key.key_id}. Ask again.")
                if judged is not None and placing is None:
                    self._note(judged, head.digest)
                moving = lambda: self._moving(evidence, observed, fresh, source)  # noqa: E731
                try:
                    if placing is not None:
                        appended = placing(moving)
                    elif replaced is None:
                        appended = append_entry(self.repository, entry, self.key, head.commit, objects=objects,
                                                referenced=list(referenced), moving=moving)
                    else:
                        appended = append_on_side(self.repository, entry, self.key, head.commit, replaced, objects,
                                                  moving=moving)
                except (StateRefused, AppendFailed) as why:
                    raise AdmissionHalted(f"nothing is appended: {why}") from None
                except _ObservationMoved as moved:
                    raise self._refusal(moved.live, moved) from None
                try:
                    chain = self.chain()
                    if len(chain.entries) <= appended.position \
                            or chain.entries[appended.position].commit != appended.commit:
                        raise AdmissionHalted("the chain read after it does not hold it")
                    self.distribute(chain.entries[appended.position], chain)
                    chain, held, _ = self._settled(chain)
                except (AdmissionHalted, ChainRejected, OSError) as why:
                    raise AdmissionHalted(f"entry {appended.position} is appended to the ledger, but {why}") from None
                # held at its own position, or under a later entry of the very chain that contains it: a higher head on
                # another branch proves nothing about this entry
                if not held.current or held.head < appended.position \
                        or chain.entries[appended.position].digest != appended.digest:
                    raise AdmissionHalted(f"entry {appended.position} is appended but not yet held by a witness quorum "
                                          "(§22.4)" + _lacking(held))
                self._offer(chain, chain.entries[appended.position])
        return appended

    def _appending(self, entry: Mapping[str, Any], objects: Mapping[str, bytes] | None, notices: int) -> None:
        """The disk gate of appending ``entry`` (Phase G GR58)."""

        estimate = len(canonical_json(dict(entry))) + resources.APPEND_MARGIN + notices + sum(
            len(v.encode("utf-8") if isinstance(v, str) else v) + resources.OBJECT_MARGIN
            for v in (objects or {}).values())
        resources.check_disk(self.home.root, estimate, f"appending entry {entry['position']}")

    def _offer(self, chain, entry: LedgerEntry) -> None:
        """Give a recovery record that its sets hold, once, to every other witness of a chain at hand that answers, so
        that who reads the abandoned side there sees the conflict (HR22). It decides nothing, and is not tried again."""

        if not is_recovery(entry):
            return
        with contextlib.suppress(OSError, ValueError, AppendFailed, AdmissionHalted):
            sides = self.reading(chain, (), self._replaced(chain, entry) or ()).sides
            holding = {w for stage in stages(chain, entry.position) for w in stage.model.witnesses}
            others = [w for c in (chain, *(side.chain for side in sides)) for w in lineage_witnesses(c) if w not in holding]
            reports, *_ = self._ask(chain, dict.fromkeys(others), self._pinned())
            if self._retirement:
                return
            checkpoint = self._checkpoint(chain, entry)
            for witness in self._files(w for w, held in reports.items() if held is not None).values():
                with contextlib.suppress(OSError, ValueError, AppendFailed):
                    write_checkpoint(witness, checkpoint)

    def _note(self, record: Mapping[str, Any], after: str) -> None:
        """Keep that this gate judged ``record`` after the entry ``after``, before it is appended (HR11). One whose
        append never happens has no effect."""

        try:
            publish_private(self.home.judged(self.ledger_id, record["id"]), _judgment(record, after))
        except (OSError, HomeRefused) as why:
            raise AdmissionHalted(f"nothing is appended: the judged resolution cannot be noted: {why}") from None

    def _still_held(self, head: LedgerEntry) -> tuple[Any, IncidentVerdict | None]:
        """Under the writer's lock, before an ordinary append: the ledger still qualifies at ``head``. The
        compare-and-swap alone would miss a ref that moved and was moved back (Phase H R24-B3)."""

        chain, held, _ = self._settled()
        if not chain.entries or chain.entries[-1].commit != head.commit:
            raise AppendRefused(f"ledger {self.ledger_id} moved from {head.commit}")
        if not held.current or held.provisional is not None or held.head_digest != head.digest:
            raise AdmissionHalted(f"the ledger is {held.state} at {held.head}, provisional {held.provisional} (§23.4): "
                                  f"nothing is appended after {head.entry['position']}" + _lacking(held))

        return chain, held.incident

    def _halt_for_incident(self, verdict: IncidentVerdict | None) -> None:
        if verdict is not None and verdict.open_files:
            raise IncidentOpen(f"a security incident is open for {self.ledger_id}: this request is not decided; "
                               "give it again when the incident is closed")

    # -- one request --------------------------------------------------------------------------------------------

    def admit(self, request: Any, obs: str | None = None) -> Decision:
        """Decide ``request`` at the held head; a writer that absorbs the observed head, loses the ledger's
        compare-and-swap or finds the live ref moved re-reads from the held head and revalidates (§8.3 step 9, §21.3;
        step 6b; gate-lift plan R93), a bounded number of times per kind of retry before it halts. The entry policy
        refuses first, before validation, on every route (F120).

        Without a publisher ``obs`` is the caller's, as built. With one, Admission reads the live ref itself (R93),
        and ``obs`` must not be given. ``PublicationWaiting`` (R102) leaves at once and spends no retry."""

        request = without_request_id(request)
        self._entry(request)
        if self.publisher is not None and obs is not None:
            raise ValueError("composed with a publisher, Admission reads the live integration ref itself (R93)")
        lost = absorbed = moved = 0  # each bounded on its own: an absorption spends no compare-and-swap retry
        while lost < _CAS_ATTEMPTS and absorbed < _CAS_ATTEMPTS and moved < _CAS_ATTEMPTS:
            try:
                decision = self._admit_once(request, obs)
            except AppendRefused as why:  # also one not known to have moved the ref: reading again tells (§22.4)
                lost += 1
                if lost == _CAS_ATTEMPTS:
                    raise AdmissionHalted(f"no decision after {lost} attempts: {why}") from None
                continue
            except _ObservationMoved:
                moved += 1
                continue
            if decision is not None:
                return decision
            absorbed += 1
        raise AdmissionHalted("the ledger kept moving under this writer (§21.3)")

    def _admit_once(self, request: Any, obs: Any) -> Any:
        rid = request_id(request)
        chain = self.held_head(request=rid)
        entries = chain.entries[: chain.readable_through + 1]
        support = derive(chain, self.trees, ancestry=self.ancestry, parents=self.parents)
        self._held_history = (chain, support.s.h)
        self._halt_if_corrupt(support.s.h)  # R116: before validation and before the procedure appends anything
        found = self.recorded(entries, rid)
        if found is not None and (self.publisher is None or pending_effect(support.s.h) is None):
            return self._recorded_decision(rid, found)
        if found is None:
            self.signer()  # its decision will be signed: asked before anything is imported (Phase H H7R1)
        expected = self._expected(entries)
        # §8.3 step 9, I6 (1): reconcile the integration head; with a publisher composed, the procedure first (R101),
        # including for a retried, already-recorded request (§22.4: "an admitted entry carries it -> proceed to
        # publication") and after a completed provisional entry (``held_head``)
        reconciled = self._reconcile(chain, entries, support, obs, for_request=found is None)
        if not isinstance(reconciled, str):
            # an absorption or a fence was appended: from the held head again, since another writer may
            # have appended, retired the ledger or left a provisional entry since (§22.4, §24.2; review XR-C1)
            return reconciled
        obs = reconciled
        if found is not None:
            return self._recorded_decision(rid, found)
        # "E becomes obs" (§22.2): an accepted equivalent publication is this entry's B, retained (R95) before
        # validation and the trial, which read the ledger repository's graph (``_observation`` imported it)
        referenced = self._retain([obs] if obs != expected else [])

        reasons, refused, passing, auth, alone, salvage, integrating = self.validate(request, chain, entries,
                                                                                    observed=obs, support=support)
        decision = "REJECT" if reasons or blocking(refused, alone) else "ACCEPT"
        if decision == "ACCEPT":
            # step 9 first drops what names a record or transformation a later step dropped: an ordinary refusal,
            # so the request is rejected and its never-lost records salvaged (reading F40; review 2981f738 N1)
            kept, drops = self.cascade(passing, chain)
            if drops:
                refused += drops
                passing = kept
                decision = "REJECT"
        if decision == "ACCEPT":
            admitted = passing
        elif auth is not None and auth.ok:  # never-lost salvage after the binding authenticated (§8.3 step 6)
            if salvage is not None:  # judged at the head, where the rejecting entry admits them (F27)
                kept, out = salvage
                read = {r["id"] for r in kept} | {rid for rid, _ in out}
                refused = [(rid, why) for rid, why in refused if rid not in read] + list(out)
                passing = [r for r in passing if not never_lost(r)] + list(kept)
            admitted = [r for r in passing if never_lost(r) and salvageable(r)]
            refused += [(r["id"], ("SCHEMA_UNSUPPORTED",)) for r in passing if (
                never_lost(r) and not salvageable(r) or r["kind"] == "INTAKE_OFFER"
                and not (self.fixture_offers and support.s.h.ruleset(support.s.n)["system"] in JOINT_FIXTURE_SYSTEMS)
            )]
            check_gates = support.s.h.ruleset(support.s.n)["system"] == CUTOVER_RULESET and any(
                r["kind"] == "GATE_DECISION" and r["outcome"] == "REJECT" for r in admitted)
            if check_gates:
                # SD-258/SD-259: only /4 tightens REJECT salvage; earlier systems keep R151's behavior.
                good = verified_objects(request.get("objects"))[0]
                entry = self.admission_entry(entries[-1], obs, rid, "REJECT", reasons, admitted, refused, obs)
                tried = self.trial(chain, entry, good | auth.objects)
                currency = Currency(support)
                kept = []
                for record in admitted:
                    codes = gate_reject_salvage_codes(record, currency, tried)
                    if codes:
                        refused.append((record["id"], tuple(sorted(codes))))
                    else:
                        kept.append(record)
                admitted = kept
            admitted, drops = self.cascade(admitted, chain)
            refused += drops
        else:
            admitted = []
        good = verified_objects(request.get("objects") if isinstance(request, Mapping) else None)[0]
        objects = {d: good[d] for r in admitted for d in referenced_objects(
            r, gate_cores=support.s.h.ruleset(support.s.n)["system"] == CUTOVER_RULESET,
            available_objects=support.s.h.objects | good) if d in good}
        if admitted and auth is not None:
            objects.update(auth.objects)  # the binding, so derivation reads it from the ledger alone (§12.2)
        if auth is not None and auth.reissue is not None:
            # a never-lost record under an unlisted retired envelope: refused by identity, its bytes and its binding
            # retained by content identity with the refusal, inert (S0 never reads them; §8.3 step 3)
            for record in passing:
                if never_lost(record):
                    body = {k: v for k, v in record.items() if k != "id"}
                    objects[record["id"]] = canonical_json(body)
                    refused.append((record["id"], ("AUTH_ENVELOPE",)))
            for record in retained_attestations(passing, request.get("binding"), objects):
                # the co-signer's attestation of a retained record, which the co-signature authenticated: kept with
                # the refusal as the evidence for its class, so its resubmission stays mechanical and keeps the
                # attester (review of 4f5caedb, N1, route (i))
                objects[record["id"]] = canonical_json({k: v for k, v in record.items() if k != "id"})
                refused.append((record["id"], ("AUTH_ENVELOPE",)))
            objects.update(auth.objects)
        head = entries[-1]
        merit_reasons = reasons - self._integration_merits
        merit = on_merits(merit_reasons) or bool(reasons and not merit_reasons)
        refused_x = integrating if decision == "REJECT" and auth is not None and auth.ok and merit \
            else None  # a refusal of the candidate itself routes a new iteration (F35); nothing else does
        sent = request.get("records") if isinstance(request, Mapping) else None
        bodies = {r["id"]: r for r in (sent if isinstance(sent, list) else [])
                  if isinstance(r, Mapping) and isinstance(r.get("id"), str)}
        retained = {r for r, why in refused if isinstance(why, Retained) and r in bodies}
        for r in retained:  # R31: the (g)-derived refusals keep their record's canonical bytes, inert
            objects[r] = canonical_json({k: v for k, v in bodies[r].items() if k != "id"})
        # R117 / §21.2: a result submits X before integration. Retain only admitted submissions (refused bytes
        # stay inert), at the append that first names them; integration retention alone leaves pending
        # candidates at the mercy of product GC.
        submitted = [r["target"][key] for r in admitted if r["kind"] == "TASK_RESULT" and submits(r["target"])
                     for key in ("base", "candidate")]
        referenced = list(dict.fromkeys([*referenced, *self._retain(submitted)]))
        entry = self.admission_entry(head, obs, rid, decision, reasons, admitted, refused, obs, refused_x,
                                     retained)
        if decision == "ACCEPT" and request.get("adopted_deltas"):
            # the committed entry is the trial's: a records-only adoption carries its frame's deltas and never
            # integrates (6c; reading F27; plan check of 97d9824 N2)
            frame = adoption_frame(derive(chain, self.trees, ancestry=self.ancestry, parents=self.parents).s, obs,
                                   request["adopted_deltas"])
            entry["admission"]["adopted_deltas"] = frame.entry_deltas()
        elif decision == "ACCEPT" and request.get("candidates") and not (self._one is not None
                                                                          and self._one.records_only):
            # (a principal's one-request candidate decided records-only integrates nothing: R121's second step)
            # R95: the merge branch's C_n is written only for an accepted request, after authentication and every
            # check (gated's included), so no refused or unauthenticated request writes or halts anything; validation
            # read tree(C_n) from the spec (``integration_frame_at``) and the trial from its overlay (the review of
            # 58079dcd, note 2). On the one-request path X is read from R120's pre-trial
            framing = self._one.pretrial if self._one is not None else support
            self._integration_commit(request, framing, obs)
            # I8's entry, the trial's (R107): base_commit = obs = B_n, admitted_commit = C_n, integrates = id(Y),
            # adopted_deltas = frame.entry_deltas(), read from the one owner the trial reads (frames.integration_fields)
            frame = integration_frame(request["candidates"][0], framing, obs)
            fields, _ = integration_fields(frame, obs)
            entry["admission"].update(fields)
            # R95: C_n in every branch with an effect (the unmoved C imported now), and the frame's rerun commits,
            # referenced by the entry commit
            effect = self._retain([fields["admitted_commit"]]) if fields["admitted_commit"] != obs else []
            x = integrating if integrating is not None else frame.x.rebases or frame.x.id
            referenced = list(dict.fromkeys([*referenced, *effect,
                                             *self._retain(self._rerun_commits(framing.s, x))]))
        if decision == "ACCEPT":
            offered = [r["target"][key] for r in admitted if r["kind"] == "INTAKE_OFFER" for key in ("base", "commit")]
            referenced = list(dict.fromkeys([*referenced, *self._retain(offered)]))
        problems = entry_violations(entry) + [p for r in admitted for p in
                    entry_record_problems(r, active_schema(entries), entries)]
        if problems:  # nothing that would break the chain is ever appended
            raise EntryInvalid(f"the entry for {rid} would not verify: {problems}")
        appended = self.commit(entry, head, objects=objects, referenced=referenced, observed=obs)
        section = entry["admission"]
        self._published(appended.position, (section["base_commit"], section["admitted_commit"])
                        if decision == "ACCEPT" and section["admitted_commit"] != section["base_commit"] else None)
        return Decision(rid, decision, tuple(sorted(reasons)), tuple(r["id"] for r in admitted), tuple(refused),
                        appended.position, appended=True)

    @staticmethod
    def _recorded_decision(rid: str, found: LedgerEntry) -> Decision:
        section = found.entry["admission"]
        return Decision(rid, section["decision"], tuple(section["reasons"]),
                        tuple(r["id"] for r in found.entry["records"]),
                        tuple((x["record_id"], tuple(x["reasons"])) for x in section["refused"]),
                        found.entry["position"], appended=False)

    def _incident_context(self):
        chain = self.chain()
        held = self.qualification(chain)
        reports, statements, seen, pin = self._answers[2]
        if not readable_ledger(chain, pin):
            raise EntryInvalid("this ledger's genesis cannot be read")
        admitted, _ = self.home.incident_prefix(chain, held, reports, statements, seen, pin)
        entries = chain.entries[:chain.readable_through + 1]
        marked = seen.position if (seen is not None and seen.position < len(entries)
                                   and entries[seen.position].digest == seen.entry_digest) else None
        return entries, admitted, marked

    def prepare_incident(self, action: str, actor: str, *, at: int | None = None, exposed: Iterable[str] = (),
                         outcome: str | None = None, opening: str | None = None, replaces: Iterable[str] = (),
                         record: int | None = None, account: Iterable[str] = (), document: str | None = None) -> tuple:
        """Build the body on the readable prefix. A close uses only the last admitted entry."""

        body = {"incident": action, "ledger_id": self.ledger_id, "actor": actor,
                "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        if action == "OPEN":
            body["exposed"] = list(exposed)
        else:
            body.update(outcome=outcome, opening=opening, replaces=list(replaces), account=list(account),
                        document=document)
        self._scan_incident(body)
        entries, admitted, marked = self._incident_context()
        proved = admitted[-1].position if admitted else marked
        if action == "CLOSE" and not admitted:
            raise EntryInvalid("a closing needs the last admitted entry of a qualified or retired ledger")
        position = proved if at is None else at
        if position is None:
            raise EntryInvalid("this home cannot prove an entry admitted: give --at POSITION")
        if not 0 <= position < len(entries) or proved is not None and position > proved:
            raise EntryInvalid("choose an entry in the readable admitted prefix")
        body.update(genesis_digest=entries[0].digest, entry=_incident_identity(entries[position]))
        if action == "CLOSE":
            if record is not None and not 0 <= record < len(admitted):
                raise EntryInvalid("--record names an admitted entry position")
            body["record"] = None if record is None else _incident_identity(admitted[record])
            self._incident_closing(body, admitted, entries, prepare=True)
        self._check_incident(body, entries, admitted, marked)
        return body, proved is not None

    @staticmethod
    def _scan_incident(body: Any) -> None:
        problem = incident_refusal(body)
        if problem is not None:
            raise EntryInvalid(problem)
        try:
            if len(canonical_json(body)) <= JSON_BYTES:
                return
        except (ValueError, TypeError, RecursionError):
            raise EntryInvalid("the incident body is not canonical JSON") from None
        raise EntryInvalid("SCHEMA_BOUND in the incident body: it exceeds the JSON bound")

    def _check_incident(self, body: Any, entries: tuple, admitted: tuple | None, marked: int | None):
        self._scan_incident(body)
        if not incident_body(body):
            raise EntryInvalid("the incident body has the wrong fields or values")
        if (body["ledger_id"], body["genesis_digest"]) != (self.ledger_id, entries[0].digest):
            raise EntryInvalid("the incident is for another ledger or genesis")
        anchor = incident_entry(entries, body["entry"])
        if anchor is None:
            raise EntryInvalid("the incident entry is not on this readable chain")
        proved = admitted[-1].position if admitted else marked
        if body["incident"] == "CLOSE" and (not admitted or anchor != admitted[-1]):
            raise EntryInvalid("the closing must name the last admitted entry of a qualified or retired ledger")
        if proved is not None and anchor.position > proved:
            raise EntryInvalid("the incident entry is beyond the admitted prefix")
        humans = trust_roots(entries[:anchor.position + 1]).humans
        if body["actor"] not in humans:
            raise EntryInvalid("the incident needs a human key in force at its entry")
        return humans

    def _incident_closing(self, body: dict, admitted: tuple, readable: tuple, *, prepare: bool = False) -> None:
        if not closing_record(body, admitted):
            raise EntryInvalid("the outcome needs an admitted record of the required kind, or none where allowed")
        outcome, account, document = body["outcome"], body["account"], body["document"]
        if not any(text.strip() for text in account) and (outcome == "ERROR" or document is None):
            raise EntryInvalid("a closing needs an account, or for rotation and retirement a private document")

        directory = self.home.incident_directory(self.ledger_id)
        files, marks = self.home.incident_files(directory)
        files = tuple(files)
        genesis = admitted[0].digest
        verdict = incident_verdict(((digest, data) for _, digest, data in files), marks, self.ledger_id,
                                   genesis, admitted, trust_roots)
        reasons = dict(verdict.open_files)
        parsed = {digest: incident_record(data) for _, digest, data in files if digest is not None}
        lapsed = marks | set(verdict.lapses)
        opening = body["opening"]
        if prepare and opening is None:
            if len(verdict.open_files) != 1 or verdict.open_files[0][0] is None:
                raise EntryInvalid("name the opening with --opening DIGEST")
            opening = verdict.open_files[0][0]
            found = parsed[opening]
            if found is not None and found[0]["incident"] == "CLOSE" and opening in lapsed:
                opening = found[0]["opening"]
        if not is_file_digest(opening):
            raise EntryInvalid("the opening needs an incident file digest")

        def damaged(digest):
            return parsed[digest] is None or reasons.get(digest) == "opening signature does not verify"

        def name_digest(name):
            return name.removesuffix(".json")

        if prepare and opening in parsed and damaged(opening):
            opening = next((name_digest(name) for name, digest, _ in files
                            if digest == opening and is_file_digest(name_digest(name))), opening)
        named_damage = {digest for name, digest, _ in files if digest is not None and damaged(digest)
                        and name_digest(name) == opening}
        old = {digest for digest in lapsed if (found := parsed.get(digest)) is not None
               and found[0]["incident"] == "CLOSE" and found[0]["opening"] == opening
               and (found[0]["ledger_id"], found[0]["genesis_digest"]) == (self.ledger_id, genesis)}
        if prepare:
            damaged_old = {digest for name, digest, _ in files if digest is not None and damaged(digest)
                           and name_digest(name) in old}
            body["opening"] = opening
            body["replaces"] = list(dict.fromkeys([*body["replaces"], *sorted((old | named_damage | damaged_old)
                                                                            - {opening})]))
        replacements = set(body["replaces"])
        if opening not in parsed and not replacements.intersection(named_damage):
            raise EntryInvalid("the named opening is absent")
        found = parsed.get(opening)
        if found is not None and found[0]["incident"] == "CLOSE":
            raise EntryInvalid("name the incident's opening, not a closing")
        if opening in replacements or any(d not in parsed or not (d in old or damaged(d)) for d in replacements):
            raise EntryInvalid("each replacement must name a present damaged file or a lapsed closing of this opening")
        if outcome == "ROTATED" and found is not None and found[0]["incident"] == "OPEN":
            exposed = set(found[0]["exposed"])
            stored = {d for e in readable for d in e.objects if d in exposed}
            reference = body["record"]
            noticed = () if reference is None else admitted[reference["position"]].lifecycle["fields"]["objects"]
            if stored.difference(noticed):
                raise EntryInvalid("the redaction notice must include every exposed digest the ledger stores")

    def admit_incident(self, body: Any, signature: str) -> str:
        """Take a signed incident file without appending. A refused intake leaves no incident data."""

        self._scan_incident(body)
        if not incident_body(body):
            raise EntryInvalid("the incident body has the wrong fields or values")
        with self._writer(), self.home.high_water(self.ledger_id).moving(self._writing):
            entries, admitted, marked = self._incident_context()
            humans = self._check_incident(body, entries, admitted, marked)
            if not incident_signature(body, signature, humans):
                raise EntryInvalid("the incident needs its named human's verifying signature in ssds-incident")
            if body["incident"] == "CLOSE":
                self._incident_closing(body, admitted, entries)
            data = canonical_json({"body": body, "signature": signature})
            if len(data) > JSON_BYTES:
                raise EntryInvalid("SCHEMA_BOUND in the signed incident file: it exceeds the JSON bound")
            digest = hashlib.sha256(data).hexdigest()
            try:
                self.home.publish_incident(self.ledger_id, digest, data)
            except OSError as why:
                raise AdmissionHalted("the incident file could not be published durably and may already be there: "
                                      f"repeat the signed intake ({why.strerror})") from None
        return digest

    def _lifecycle_successor(self, entries: tuple, successor: str | None) -> tuple[dict, int]:
        """A qualified successor in this home, disjoint from every human key of the old chain (H5R9)."""

        if not is_unit(successor) or successor == self.ledger_id:
            raise EntryInvalid("the successor must name another ledger")
        other = Admission(self.home, successor, self.trees)
        chain = other.chain()
        held = other.qualification(chain)
        if not held.current:
            raise EntryInvalid("the successor must qualify in this home")
        old = trust_roots(entries)
        new = trust_roots(chain.entries[:held.head + 1])
        if (old.humans.keys() | old.former_humans) & (new.humans.keys() | new.former_humans):
            raise EntryInvalid("the successor registers a human key already registered on the old ledger")
        return {"ledger_id": successor, "genesis_digest": chain.entries[0].digest}, held.head + 1

    def prepare_operator_lifecycle(self, kind: str, actor: str, fields: Any, successor: str | None,
                                   obs: str | None = None) -> tuple:
        """The checked unsigned record and its head-bound message at the reconciled observation."""

        chain = self.held_head()
        entries = chain.entries
        head = entries[-1]
        history = self._history(chain)
        if obs is not None and (self._observe() != obs or not self._observation(history, obs)):
            raise AdmissionHalted("the observed branch or the ledger head moved: run preparation again")
        roots = trust_roots(entries)
        if actor not in roots.humans:
            raise EntryInvalid("preparing a lifecycle record needs a human key in force at the held head")
        count = None
        if kind == "LINEAGE_RETIREMENT":
            successor_fields, count = self._lifecycle_successor(entries, successor)
            fields = {"successor": successor_fields}
        record = with_id({
            "kind": kind, "schema": active_schema(entries), "actor": actor,
            "ruleset": record_ruleset(history.ruleset(head.position)),
            "actor_class": "HUMAN", "frame": "ADMITTED", "target": None, "basis": [], "outcome": None, "reason": [],
            "supersedes": [], "binding": None, "governs": chain.genesis["governs"], "provenance": None, "refs": [],
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "fields": fields})
        self._scan(record, lambda: chain)
        problems = record_violations(record)
        if not problems:
            if kind == "REDACTION_NOTICE":
                problems = redaction_problems(fields, {d for e in entries for d in e.objects})
            else:
                problems = _content_problems(kind, fields, roots, head.position + 1, self.ledger_id)
        if problems:
            raise EntryInvalid(f"the {kind} cannot be prepared: {problems}")
        only_human = (kind == "KEY_LIFECYCLE" and fields["action"] == "COMPROMISED"
                      and fields["key"]["role"] == "HUMAN" and set(roots.humans) == {fields["key"]["id"]})
        return record, lifecycle_message(self.ledger_id, head.position + 1, head.digest, record), count, only_human

    def admit_operator_retirement(self, record: dict, signature: str) -> tuple[int, bool | None]:
        """After the same successor check at intake, use the existing retirement gate and completion."""

        with self._writer():
            chain = self.held_head()
            fields = record.get("fields")
            self._scan(record, lambda: chain)
            problems = retirement_problems(fields, self.ledger_id)
            if problems:
                raise EntryInvalid(f"the retirement cannot be admitted: {problems}")
            successor, _ = self._lifecycle_successor(chain.entries, fields["successor"]["ledger_id"])
            if fields["successor"] != successor:
                raise EntryInvalid("the successor no longer has the signed genesis: prepare the retirement again")
            return self.admit_lifecycle(record, signature, None, _report_retirement=True)

    def lifecycle_message(self, record: Mapping[str, Any]) -> bytes:
        """The bytes the human gate signs to admit ``record`` as this ledger's next entry (§25.2)."""

        self._scan(record, self.chain)
        chain = self.chain()
        head = chain.entries[chain.readable_through]
        return lifecycle_message(self.ledger_id, head.entry["position"] + 1, head.digest, record)

    def admission_entry(self, head: LedgerEntry, obs: str, rid: str, decision: str, reasons: Iterable[str],
                        admitted: list[dict], refused: Iterable[tuple[str, tuple[str, ...]]], expected: str,
                        integrates: str | None = None, retained: Iterable[str] = ()) -> dict:
        """The ``ADMISSION`` entry that records a decision after ``head``: what is appended, and what a trial
        extension derives over (reading F10). A ``retained`` refusal names its record's stored bytes (R31)."""

        kept = set(retained)

        return {"ledger_id": self.ledger_id, "position": head.entry["position"] + 1, "schema": schema_after(head), "prev": head.digest,
                "entry_kind": "ADMISSION", "host_key_id": self.key.key_id, "incarnation_id": self.incarnation_id,
                "obs": obs, "absorption": None, "lifecycle": None, "records": list(admitted),
                "admission": {"request_id": rid, "decision": decision, "reasons": sorted(reasons),
                              "base_commit": expected, "admitted_commit": expected, "adopted_deltas": [],
                              "integrates": integrates,
                              "refused": [{"record_id": r, "reasons": list(why), **({"object": r} if r in kept else {})}
                                          for r, why in refused]}}

    def trial(self, chain, entry: Mapping[str, Any], objects: Mapping[str, bytes] | None = None, frame=None, *,
              carrier: HumanCarrier | None = None):
        """The derived state as if ``entry`` were appended to ``chain`` (reading F10), after ``frame``'s
        transformation when given (reading F27); nothing is written."""

        return trial(chain, self.trees, entry, objects, frame, self.ancestry, self.parents, carrier=carrier)

    def admit_lifecycle(self, record: Mapping[str, Any], signature: str, obs: str | None, *,
                        objects: Mapping[str, bytes] | None = None, showing: Mapping[str, Any] | None = None,
                        source: Source | None = None, excused: Any = None,
                        _report_retirement: bool = False) -> int | tuple[int, bool | None]:
        """Admit a human-gated lifecycle record (§25.2): its actor is a registered human whose signature over the
        record, for this ledger at this position after this head, verifies, and its fields are well formed for its
        kind (:mod:`.lifecycle`). The approval is kept in the record's provenance. Returns the position.

        A ``KEY_LIFECYCLE`` record carries the observed integration head, which must be the expected one, at the held
        head. A recovery-tier record carries ``obs = null`` (§22.1) and passes the recovery gate (reading F50): its
        kind's admissible qualification states, and the trial qualification of the extended chain (F51). A
        ``LINEAGE_RETIREMENT`` is admitted at the settled held head and its statement then published (F45); every
        other recovery kind follows the replica's last readable entry, and is refused until its own part of step 7
        supplies its content check. A ``LEDGER_LOSS`` or ``FORK_RESOLUTION`` with a ``source`` follows that chain's last
        entry instead, and the ledger continues from there (Phase H HR14); so does any of the three records that change
        or choose, on a step back (HR25). ``objects`` holds the scope of a record that references one (HR24), and
        ``excused`` the entries that the human was shown to have retired or replaced the key they sign with (HR34).

        The record is scanned before anything else is done with it or its ``source`` (Phase H H7R4)."""

        self._resumed()
        self._scan(record, lambda: self._continued_from(source))
        kind = record.get("kind") if isinstance(record, Mapping) else None
        if isinstance(kind, str) and kind not in _INCIDENT_LIFECYCLES \
                and os.path.lexists(self.home.incident_directory(self.ledger_id)):
            _, held, _ = self._settled()
            if held.current:
                self._halt_for_incident(held.incident)
        if source is not None and (kind not in RECOVERY_RECORDS or guarded_member(record)):
            raise EntryInvalid(f"only a {' or a '.join(sorted(RECOVERY_RECORDS))} is appended after a named entry")
        if not isinstance(kind, str) or kind not in RECOVERY_STATES or guarded_member(record):
            return self._admit_lifecycle(record, signature, obs, objects, showing, excused)
        # a recovery chooses what is abandoned: the writer's lock is held from its evidence to its last write, and the
        # evidence is computed again if a reader moved the mark meanwhile (Phase H HR6, R26-3)
        with self._writer():
            for _ in range(_CAS_ATTEMPTS):
                try:
                    if source is not None:
                        return self._admit_on_side(record, signature, obs, source, objects, excused)
                    return self._admit_lifecycle(record, signature, obs, objects, showing, excused,
                                                 report_retirement=_report_retirement)
                except _MarkMoved:
                    continue
        raise AdmissionHalted("the high-water mark kept moving under this recovery (§23.4)")

    @staticmethod
    def _scan(record: Any, chain: Callable[[], Any], named: bool | None = None) -> None:
        """Refuse ``record`` for a text that may not enter the ledger (Phase H H7R4). ``chain`` reads the chain that it
        goes on from, for what the record may repeat of what is in force there."""

        problem = lifecycle_refusal(record, lambda part: _repeats(record, part, chain), named)
        if problem is not None:
            raise EntryInvalid(problem)

    def _continued_from(self, source: Source | None) -> Any:
        """The chain that a record with this ``source`` goes on from, read for :meth:`_scan` alone: no witness is asked,
        and nothing is imported."""

        if source is None:
            return self.chain()
        if source.head is not None and not is_commit(source.head):
            raise AdmissionHalted("the head that is named is no entry commit")
        with self._replacing(source) as lost:
            if lost is not None:
                return read_chain(lost.view, self.ledger_id, source.head)
        replica = self.chain()
        with contextlib.nullcontext(self.repository) if source.path is None else self._viewing(source) as view:
            chain = read_chain(view, self.ledger_id, source.head)
        if chain.entries[0].digest != replica.entries[0].digest:
            raise AdmissionHalted("the source begins with another genesis: it is not this ledger's (§23.8)")
        return chain

    def _admit_lifecycle(self, record: Mapping[str, Any], signature: str, obs: str | None,
                         objects: Mapping[str, bytes] | None, showing: Mapping[str, Any] | None, shown: Any, *,
                         report_retirement: bool = False) -> int | tuple[int, bool | None]:
        submitted_objects = objects
        kind = record.get("kind") if isinstance(record, Mapping) else None
        evidence: Any = _STORED
        if guarded_member(record):
            # L8e's member guards on this entry path too (gate-lift plan revision 144): an {absorption} identity
            # basis (R160, L8f) rides on any lifecycle kind, KEY_LIFECYCLE and the opted-in MODE_TRANSITION included,
            # and F1 passes them; refused before any state is read and before any entry is built
            raise EntryInvalid("a lifecycle record carries a member Admission does not yet accept (L8e's member guard)")
        if kind == "LINEAGE_MIGRATION":
            # refused before any state is read until Q-F16 places it; its field checks still say what else is wrong
            # (review 80222c2 N1): §24.2's migration binds a new genesis, so its path may not be the held head at all
            problems = migration_problems(record.get("fields"), self.ledger_id)
            raise EntryInvalid(f"the lifecycle record cannot be admitted: {problems}")
        opted = self.opted(kind)
        if kind not in _HEAD_KINDS and kind not in RECOVERY_STATES and not opted:
            raise EntryInvalid(f"a lifecycle record of kind {kind!r} is not admitted through this path")
        if opted:  # the installed entry policy first: F1 where the observe-only composition is in force (GR9)
            self._entry({"records": [record]})
            if kind == "RULESET_ADOPTION":
                adoption_record_guard(record)
        if kind in _HEAD_KINDS or opted:
            chain = self.held_head()
        else:
            if obs is not None:
                raise EntryInvalid("a recovery lifecycle entry carries obs = null (§22.1)")
            # ``evidence``: the mark this state was judged with, which the append needs unmoved (Phase H HR6)
            # What a crash interrupted is completed first (HR11). What stays un-held does not refuse the request, which
            # is judged on what is read: a redesignation is appended over another host's provisional entry, and its
            # admission settles that prefix (§22.4; review 7d2d1c0 N1)
            with self._refusing():
                chain, held, evidence = self._completed(*self._settled())
                if self._ends_retired(chain):
                    with contextlib.suppress(AdmissionHalted):  # the refusal follows either way
                        self.publish_retirement(chain)
            reading = self._unretired(chain)
            with self._refusing():
                unsigned = self._unsigned(chain, held)
            if not admissible(kind, held):
                raise AdmissionHalted(f"a {kind} is not admitted while the ledger is {held.state}"
                                      f"{' with a provisional entry' if held.provisional is not None else ''} "
                                      f"(reading F50){unsigned}")
            self._continues(reading, unsigned)
            if held.current and held.provisional is None:
                with self._refusing():
                    chain = self.held_head()  # the settled head (§24.2): the mark raised, a retired ledger halted
        entries = chain.entries[: chain.readable_through + 1]
        observing = kind in _HEAD_KINDS or opted
        # R116 before validation, recovery kinds included (§5.7's route is Phase H's). A null-obs recovery entry is
        # checked on the ledger repository's retained content, so it never waits for the integration host (§22.1:
        # "recovery never waits for the integration host"; §22.4: "recovery lifecycle entries need only the replica
        # and witnesses"; L7c's checks, K1)
        history = History(chain, self.trees, ancestry=self.ancestry, parents=self.parents) if observing \
            else self._retained_history(chain)
        self._halt_if_corrupt(history)
        referenced: list[str] = []
        if observing:
            if self.publisher is not None:
                # the observation is the live ref, read now (§22.1: "the live integration head Admission read
                # immediately before appending it"; I9: the procedure runs "before the next append"; L7c's checks, K2):
                # a moved ref, or one at B_n of a pending effect the procedure must reconcile first, is refused, and
                # the lifecycle waits for a fresh signature after the next admission (review c06f5be N2)
                live = self._observe()
                pending = pending_effect(history)
                if live != obs or pending is not None and live == pending.base:
                    raise self._refusal(live, AdmissionHalted(
                        f"the live integration ref is {live}, not the observed head {obs}, or a "
                        f"pending publication effect is not yet reconciled (§22.3; R93, R101)"))
            expected = self._expected(entries)
            if obs != expected:
                # not absorbed here: the human approval names the ledger head it was signed after, which an
                # absorption would move; the lifecycle waits until an admission has absorbed obs (review c06f5be N2).
                # An accepted equivalent publication is acceptable as it is (§22.2; gate-lift plan R100), retained (R95)
                self.signer()  # before anything is imported (Phase H H7R1)
                if not self._observation(history, obs):
                    raise self._refusal(obs, AdmissionHalted(
                        f"the observed head {obs} is not the expected head {expected}"))
                referenced = self._retain([obs])
        roots = trust_roots(entries)
        head = entries[-1]
        position = head.entry["position"] + 1
        actor = self._approved(record, signature, head, roots.humans)
        objects = fresh = None  # ``fresh``: the new witness set the record puts in force, if it does (HR19)
        if kind == "RULESET_ADOPTION":
            try:
                _, objects = selected_policy(history, record, submitted_objects)
                if showing != adoption_impact(self, chain, record, objects, obs):
                    raise AdoptionInvalid("REF_ADOPTION", "a fresh complete head-bound impact showing is required", objects)
            except AdoptionInvalid as why:
                # Old systems/schema 1 retain the existing fail-closed boundary, with no new receipt vocabulary.
                if active_schema(entries) != 2 or history.ruleset(head.position)['system'] != CUTOVER_RULESET:
                    raise
                return self._refuse_ruleset(chain, record, signature, obs, why, referenced)
            problems = []
        elif kind == "SCHEMA_MIGRATION":
            problems = schema_migration_problems(record, active_schema(entries),
                                                  history.ruleset(head.position)['system'])
        elif kind in RECOVERY_RECORDS:
            reading = self._unretired(chain, follow=True)
            wanted, problems = self._matched(record, reading, submitted_objects, None, self._excused(record, reading, shown))
            objects, fresh = wanted.objects, wanted.new  # the qualification report and the scope (F55, F60; HR24)
        elif kind == "REDACTION_NOTICE":
            stored = {d for e in entries for d in e.objects}
            problems = record_violations(record) + redaction_problems(record.get("fields"), stored)
        elif kind == "MODE_TRANSITION":
            support = derive(chain, self.trees, ancestry=self.ancestry, parents=self.parents)
            state = support.s
            # 7b-iii-R1: on /4 the shared classifier recognizes a refusal envelope before the schema, which never
            # admits it; on /1-/3 a native rollback diagnostic is no feature, and the new form is unsupported
            fixture = state.h.ruleset(state.n)["system"] == CUTOVER_RULESET
            refusal = rollback_form_refusal(record.get("fields")) if fixture else None
            problems = [refusal] if refusal is not None else \
                [f"SCHEMA_RECORD: {p}" for p in record_violations(record)]
            rollback = not problems and is_rollback(record["fields"])
            cutover = rollback or not problems and is_subject_cutover(record["fields"])
            if rollback:
                problems = rollback_problems(support, record)
            elif cutover:
                problems = cutover_problems(support, record)
            elif not problems and "unit" in record["fields"]:
                problems = transition_problems(support, record)
                if not problems and not is_unit_cutover(record["fields"]):
                    # Native unit admission and replay share their window check.
                    x = record["frame"]["transformation"]
                    workflow = Workflow(support)
                    items = workflow.items.all
                    pending = any(item.pending is not None and item.pending.transformation == x
                                  for item in (*items, *(part for item in items for part in item.parts)))
                    if not pending and workflow.contract_pending(x) is None:
                        problems.append("ENACTMENT_FRAME: the unit transition's carrier is no longer pending")
            elif not problems:
                if fixture and record["fields"].get("mode", {}).get("mode") == "NATIVE":
                    problems = ["SCHEMA_RECORD: a native subject transition needs the cutover form"]
                elif fixture and state.mode(record["fields"]["subject"]) == "NATIVE":
                    # 7b-iii-R7: the old {subject, mode} native spelling stays refused; a rollback has its own form
                    problems = ["SCHEMA_RECORD: a transition from NATIVE needs the rollback form"]
                else:
                    problems = subject_mode_problems(record["fields"], state)
                    if not problems:
                        subject = record["fields"]["subject"]
                        # Manual §1.6, §8.3 step 4, §19.4: mode changes the signature. Check only the
                        # writer, not the shared replay validators: old /3 prefixes retain their meaning.
                        # On every system (6b's pre-/3 opt-in, /3, /4), not only /3; a cutover record's
                        # freeze binds at its frame and integration instead (7b-i Repair 2).
                        if state.status1(triple_key(*state.subject_triple(subject))) in FROZEN:
                            problems.append("FREEZE_SOURCE: the subject's current triple is frozen")
            if not problems and not cutover and "subject" in record["fields"] and state.h.ruleset(state.n)["system"] in JOINT_FIXTURE_SYSTEMS:
                if record["frame"] != "ADMITTED":
                    problems.append("a subject MODE_TRANSITION has frame ADMITTED")
                problems.extend(subject_release_problems(support, record))
        elif kind == "LEGACY_RELEASE":
            malformed = record_violations(record)
            if malformed:
                raise EntryInvalid(f"the lifecycle record cannot be admitted: {malformed}")
            state = derive(chain, self.trees, ancestry=self.ancestry, parents=self.parents).s
            problems = release_problems(state, record)
        elif kind in IDENTITY_KINDS:
            # S-6 (gate-lift plan R167), opted in only: who may declare at the held head's policy, the secret scan and
            # the fork disjointness over every list the ledger declares there; refused EntryInvalid (R160's mapping)
            held_at = head.entry["position"]
            problems = record_violations(record) + identity_problems(
                kind, record.get("fields"), repository_lists(chain, held_at), position, policy_at(history, held_at),
                actor)
        else:
            problems = record_violations(record) + _content_problems(kind, record.get("fields"), roots, position,
                                                                     self.ledger_id)
        entry = self._lifecycle_entry(record, signature, obs, entries, problems)
        signed, noted = entry["lifecycle"], {}
        if kind not in _HEAD_KINDS and not opted:
            extended = self._extended(chain, entry, objects)
            self._tried(kind, extended, fresh, wanted.reach.reading if kind in RECOVERY_RECORDS else None)
            noted = {"fresh": fresh, "notices": self._notice_bytes(extended)}
            if kind == "FORK_RESOLUTION":
                noted["judged"] = signed
        appended = self.commit(entry, head, objects=objects, referenced=referenced, evidence=evidence,
                               observed=obs if observing else None, **noted)
        if kind == "LINEAGE_RETIREMENT":
            try:
                chain = self.chain()
                self.publish_retirement(chain)
            except Exception:
                if not report_retirement:
                    raise
                # The entry already has its checkpoint. A failure to read or publish its statement cannot undo it.
                try:
                    chain = self.chain()
                    held = self._published_at_quorum(chain, retirement_body(self.ledger_id, chain.entries[appended.position]))
                except Exception:
                    held = None
                return appended.position, held
            if report_retirement:
                return appended.position, True
        return appended.position

    def _approved(self, record: Mapping[str, Any], signature: Any, head: LedgerEntry,
                  *humans: Mapping[str, str]) -> str:
        """The human whose signature over ``record``, for this ledger after ``head``, verifies: one whose key is in
        force in each of ``humans``, the registered human keys of every chain the record chooses between."""

        try:
            message = lifecycle_message(self.ledger_id, head.entry["position"] + 1, head.digest, record)
        except (ValueError, TypeError, AttributeError):
            raise EntryInvalid("a lifecycle record is a JSON object canonical JSON encodes") from None
        actor = record.get("actor")
        if record.get("actor_class") != "HUMAN" or not isinstance(actor, str) \
                or any(actor not in keys for keys in humans) or not isinstance(signature, str) \
                or not all(verify_sshsig(keys[actor], message, signature) for keys in humans):
            raise EntryInvalid("a lifecycle record needs its named human's verifying approval for this ledger, position "
                               "and head" + (", by a key in force on both sides (HR14)" if len(humans) > 1 else ""))
        return actor

    def _lifecycle_entry(self, record: Mapping[str, Any], signature: str, obs: str | None,
                         entries: tuple[LedgerEntry, ...], problems: list[str]) -> dict[str, Any]:
        """The entry that carries the approved ``record`` after ``entries``, once its content has no ``problems``."""

        head = entries[-1]
        identity = record_id({**record, "provenance": None})
        if any(e.lifecycle is not None and record_id({**e.lifecycle, "provenance": None}) == identity for e in entries):
            problems = [*problems, "this lifecycle record is already admitted"]  # Review e6ac009 B5
        if problems:
            raise EntryInvalid(f"the lifecycle record cannot be admitted: {problems}")
        code = record_version_code(record, active_schema(entries))
        if code is not None:
            raise EntryInvalid(code + ': lifecycle record schema differs from its reader')
        signed = with_id({**record, "provenance": {"approval": {"actor": record["actor"], "signature": signature}}})
        entry = {"ledger_id": self.ledger_id, "position": head.entry["position"] + 1, "schema": active_schema(entries),
                 "prev": head.digest, "entry_kind": "LIFECYCLE", "host_key_id": self.key.key_id,
                 "incarnation_id": self.incarnation_id, "obs": obs, "admission": None, "absorption": None,
                 "lifecycle": signed, "records": []}
        problems = entry_violations(entry) + record_violations(signed)
        if problems:
            raise EntryInvalid(f"the lifecycle entry would not verify: {problems}")
        return entry

    # -- another side of the ledger (Phase H HR13 to HR15; ``loss.Choice``) -----------------------------------------

    def _compared(self, source: Source, *, imported: bool = False, recovery: bool = False) -> Choice:
        """One look at the replica and the chain ``source`` names, with every witness of either, judged by HR13's rule.
        ``imported``: the chosen chain is read from the ledger's own repository, and its retained content checked. For a
        ``recovery`` anything read that shows a retirement refuses first (HR12), and what is read is followed (HR22); a
        restore is no recovery kind. A source without a path is a step back on the replica's own chain (HR25). The
        replica, and the source beyond the chosen entry, may be halted: they are cut at their first faulty place (HR28).
        Over a replica that is lost or damaged everything lies in the views that :meth:`_replacing` opened, and the chosen
        chain, once ``imported``, in the new repository (HR31)."""

        with self._refusing() if recovery else contextlib.nullcontext(), contextlib.ExitStack() as held:
            pin, lost, left = self._pinned(), self._lost, None
            back = source.path is None
            replica = Lost(self.ledger_id) if lost is not None else self._cut("the replica", self._whole(
                "the replica", pin, lambda: self.chain(), begun=not recovery))
            view = self.repository if back else held.enter_context(self._viewing(source))
            own = replica if back else self._whole("the source's own head", pin, lambda: read_chain(view, self.ledger_id),
                                                   True)
            head = source.head or (own.entries[-1].commit if own.entries and not back else None)
            if not is_commit(head):
                raise AdmissionHalted(f"the source {source.path} holds no ledger ref of {self.ledger_id}, and no entry "
                                      "commit is named" if head is None else f"{head!r} is no entry commit")
            chosen = self._whole("the source", pin, lambda: read_chain(
                view if not imported else self.repository if lost is None else lost.rebuilt, self.ledger_id, head))
            for name, chain in (("the replica" if back else "the source", chosen),
                                *([] if back or source.head else [("the source's own head", own)])):
                if chain.halt is not None:
                    raise AdmissionHalted(_ends_before(name, chain))
            if lost is None and any(c.entries[0].digest != replica.entries[0].digest for c in (chosen, own) if c.entries):
                raise AdmissionHalted("the source begins with another genesis: it is not this ledger's (§23.8)")
            beside = [replica] if lost is None else []
            if own.entries and own.entries[-1].commit not in (*(e.commit for e in replica.entries[-1:]), head):
                here = self._side(chosen, own.entries[-1].commit, self.repository)  # its content is there once imported
                own = own if here is None else self._cut("the source's own chain", here)
                left = own
                beside.append(own)
            if imported and recovery:
                held.close()  # as after the append, only the ledger's own repository has the chains that are looked up
            if lost is not None:
                lost.kept = reachable(view, head)
            reading = self.reading(chosen, [w for c in beside for w in witnesses_named(c)], beside, follow=recovery)
            if lost is not None:
                replica = self._remaining(reading)
            if recovery and not self._retirement:
                self._whole_look(reading)
            choice = Choice(reading, replica, left, back)
            if not (recovery and self._retirement):
                self._judgeable(reading)
                problems = choice.refused()
                if problems:
                    raise AdmissionHalted(f"the source is refused: {'; '.join(problems)}", choice.surfaced())
                if (self._corrupt_in(chosen, imported) if lost is not None else
                        imported and not back and self._corrupt(chosen)):
                    raise AdmissionHalted("the source holds a corrupt entry, or its retained content cannot be checked "
                                          f"(R116): {_ends_before('the source', self._cut('the source', chosen))}")
        if recovery and self._retirement:
            raise RetirementRefused(tuple(self._retirement.values()))
        return choice

    def _whole(self, name: str, pin: PinnedGenesis | None, read: Callable[[], Any], absent: bool = False,
               begun: bool = False) -> Any:
        """A chain of this ledger a side is chosen from, with a readable genesis and no entry of a newer version; one of
        another version that is not read there is a halt (HR28). With ``absent``, it may also not be there; with
        ``begun``, its genesis may be faulty: a restore needs it only to be the source's."""

        try:
            chain = read()
            if absent and not chain.entries:
                return chain
            readable = readable_ledger(chain, pin) or begun and bool(chain.entries) and same_ledger(chain, pin)
        except (ValueError, OSError, TypeError, AttributeError, KeyError, RecursionError) as why:
            raise AdmissionHalted(f"{name} cannot be read: {why}") from None  # another's bytes may have any shape
        if not readable:
            raise AdmissionHalted(f"{name} has no readable genesis of this ledger")
        if pin is not None:  # so it begins with this ledger's genesis: a retirement on it counts, past a halt too
            self._keep(entries_shown([chain]))
        if chain.newer is not None:
            raise AdmissionHalted(f"{name} is halted or unreadable from {chain.readable_through + 1}, and "
                                  + _NEWER.format(chain.newer))
        return _halted(chain)

    @contextlib.contextmanager
    def _viewing(self, source: Source) -> Iterator[Path]:
        """The private view everything of ``source`` is read and imported through (``ledger.restore``). While it is open
        the chains of other heads are looked up in it too."""

        if self._view is not None:
            yield self._view
            return
        if not source.path.is_absolute():
            raise AdmissionHalted(f"the source {source.path} is not an absolute path")
        with contextlib.ExitStack() as held:
            try:
                view = held.enter_context(source_view(source.path, self.ledger_id))
            except (ValueError, OSError, AppendFailed) as why:
                raise AdmissionHalted(f"the source {source.path} cannot be read: {why}") from None
            self._view = view
            try:
                yield view
            finally:
                self._view = None

    def _import(self, source: Source, heads: Iterable[str] = ()) -> None:
        """Bring the chosen entries and all they retain into the ledger's repository, and with them the chains that end at
        ``heads``, which a record leaves behind and only the source may have (HR28). No ref names them until the move: a
        request refused afterwards leaves unreferenced objects alone."""

        with self._viewing(source) as view:
            try:
                import_commits(self.repository, view, list(dict.fromkeys((source.head, *heads))), home=self.home.root)
            except AppendFailed as why:
                raise AdmissionHalted(f"the source's entries could not be imported: {why}") from None

    def restore(self, source: Source) -> dict[str, Any]:
        """Move the ledger to the chain ``source`` names, where that abandons nothing (Phase H HR13): no record, no
        signature. It is judged where it lies, imported, and judged again from the ledger's own repository under the
        writer's lock; the ref then moves by one compare-and-swap from the head first read. The result is qualified as
        any other read is. Returns what moved. A replica that is lost or damaged is replaced instead (HR31)."""

        self._resumed()
        with contextlib.ExitStack() as held_lock:
            try:
                if self._damage() is not None:  # what is judged of it holds only while no other request replaces it
                    held_lock.enter_context(self._writer())
                lost = held_lock.enter_context(self._replacing(source))
                choice = self._restored(source, held_lock) if lost is None else self._restored_over_lost(source)
            except AppendRefused as why:
                raise AdmissionHalted(str(why)) from None
            except resources.ResourceExhausted as why:
                raise resources.ResourceExhausted(f"nothing is restored: {why}") from None
            except (AdmissionHalted, ChainRejected, HomeRefused, AppendFailed, OSError) as why:
                raise AdmissionHalted(f"nothing is restored: {why}", getattr(why, "surfaced", ())) from None
            source = replace(source, head=choice.chosen.entries[-1].commit)
            report = {"ledger_id": self.ledger_id, "restored": _names(choice.chosen.entries[-1]),
                      "replaced": _names(choice.replica.entries[-1]) if lost is None else self.damage["last"],
                      "gained": len(choice.gained),
                      "dropped": [_names(e) for e in choice.dropped], "left_out": [_names(e) for e in choice.left_out],
                      **({} if lost is None else {"damage": self.damage})}
            try:
                _, held, _ = self._settled()
            except (AdmissionHalted, ChainRejected, OSError) as why:
                raise AdmissionHalted(f"the ledger is restored to {source.head}, but {why}") from None
        return {**report, "state": held.state, "head": held.head, "provisional": held.provisional}

    def _restored(self, source: Source, held_lock: contextlib.ExitStack) -> Choice:
        """:meth:`restore` up to the move of the ref, over a replica that reads whole."""

        if source.path is None:
            raise AdmissionHalted("a restore without a source goes on from before the damage of a replica, and this one is "
                                  "not damaged")
        choice = self._restorable(source)
        source = replace(source, head=choice.chosen.entries[-1].commit)
        first = choice.replica.entries[-1].commit
        self._import(source)
        held_lock.enter_context(self._writer())
        for _ in range(_CAS_ATTEMPTS):
            choice = self._restorable(source, imported=True)
            if choice.replica.entries[-1].commit != first:
                raise AdmissionHalted(f"the ledger moved from {first} while the source was imported")
            mark = choice.reading.mark
            try:
                restore_head(self.repository, self.ledger_id, source.head, first,
                             moving=lambda: self._moving(mark, None))
                return choice
            except _MarkMoved:
                continue
        raise AdmissionHalted("the high-water mark kept moving under this restore (§23.4)")

    def _restorable(self, source: Source, imported: bool = False) -> Choice:
        choice = self._compared(source, imported=imported)
        problems = choice.unrestorable()
        if problems:
            raise AdmissionHalted("; ".join(problems))
        return choice

    def _recordable(self, kind: str, source: Source, imported: bool = False) -> Choice:
        """HR13's route for a record of ``kind`` on the chosen side, and its last entry shown admitted: choosing another
        side must not make an entry nobody admitted current along with the record (§22.4). On a step back it may be
        un-held, as under the record that is dropped; that one is dropped only where a start would not complete it
        (HR25)."""

        if kind == "WITNESS_SET_REDESIGNATION" and source.path is not None:
            raise EntryInvalid("a redesignation continues the replica's own chain: it takes no source but a step back")
        choice = self._compared(source, imported=imported, recovery=True)
        problems = choice.unrecordable(kind)
        if problems:
            raise AdmissionHalted(f"the {kind} is refused: {'; '.join(problems)}")
        if choice.back:
            with self._refusing():
                if self._lost is None and self._completable(choice.replica, self.qualification(choice.replica),
                                                            reader=True) is not None:
                    raise AdmissionHalted(_INTERRUPTED)
            return choice
        last, shown = choice.chosen.entries[-1], choice.last_shown
        if shown != last.position:
            why = f"the source's last entry, {last.position}, is not shown admitted: no record follows it (§22.4)"
            if shown is not None and shown > choice.shared:
                raise AdmissionHalted(f"{why}. Its last entry that is shown admitted is {shown}: name it with --head "
                                      f"{choice.chosen.entries[shown].commit}")
            if self._lost is not None:
                raise AdmissionHalted(f"{why}, and neither is an earlier one" if shown is None else why)
            if choice.replica.halt is not None:
                here = self._cut_short(self.reading(choice.replica))
            else:
                here = self._in_place(choice)
                here = f"In place, the replica takes {f'a {here}' if here else 'no recovery record now either'}"
            raise AdmissionHalted(f"{why}. The replica has every entry of the source that is: that side offers nothing "
                                  f"to keep. {here}")
        return choice

    def _in_place(self, choice: Choice) -> str | None:
        """The record that chooses the replica's own side, if the gate admits one now (reading F50)."""

        reading = self.reading(choice.replica)
        if reading.unfinished is not None or not reading.named:
            return None
        return reading.takes if choice.state in RECOVERY_STATES[reading.takes] else None

    def prepare_recovery(self, kind: str, actor: str, source: Source | None = None, *, witnesses: Any = None,
                         lost: Iterable[str] = ()) -> PreparedRecovery:
        """The recovery record that ``actor`` would sign now (Phase H HR15, HR26): after the replica's last entry, or after
        the one ``source`` names. ``witnesses`` is a new set for it to put in force, and ``lost`` are digests, each
        of an entry whose set it states lost or of such a set itself (HR24), or of an entry that names what cannot be read,
        after which it states that no copy of the ledger continues (HR29). Nothing is imported, moved or appended; the
        gate that admits it computes everything again."""

        lost, fields = list(lost), {"witnesses": witnesses}
        self._scan({"kind": kind, "actor": actor, "lost": lost, "head": None if source is None else source.head,
                    "fields": {"controls": fields} if kind == "LEDGER_LOSS" else fields},
                   lambda: self._continued_from(source), witnesses is not None)
        if kind not in RECOVERY_RECORDS:
            raise EntryInvalid(f"a {kind} is not prepared here: only a {' or a '.join(sorted(RECOVERY_RECORDS))} is")
        if witnesses is None and kind == "WITNESS_SET_REDESIGNATION" or witnesses is not None and kind == "FORK_RESOLUTION":
            raise EntryInvalid("a new witness set is named by a WITNESS_SET_REDESIGNATION, always, and by a LEDGER_LOSS")
        self._resumed()
        with self._replacing(source):
            return self._prepare(kind, actor, source, witnesses, lost)

    def _prepare(self, kind: str, actor: str, source: Source | None, witnesses: Any, lost: list[str]) -> PreparedRecovery:
        """:meth:`prepare_recovery`, once a replica that is lost or damaged was found to be so."""

        replica = choice = None
        if source is None:
            with self._refusing():
                chain = self.chain()
                interrupted = self._completable(chain, self.qualification(chain), reader=True) is not None
            reading = self._prepared()  # the last look, so a retirement either look showed refuses (HR12)
            chain, sides, showing = reading.chain, [reading.chain], {}
            held = currentness(chain, reading.reports, reading.statements, reading.mark, pin=self._pinned())
            if interrupted:
                raise AdmissionHalted(_INTERRUPTED)
            self._judgeable(reading)
            cut = self._cut("the replica", chain)
            if cut.halt is not None:
                raise AdmissionHalted(self._cut_short(self.reading(cut)))
            if not admissible(kind, held):
                raise AdmissionHalted(f"a {kind} is not admitted while the ledger is {held.state} (reading F50)")
            state = held.state
        else:
            with self._finishing():
                choice = self._recordable(kind, source)
            reading, chain, sides, state = choice.reading, choice.chosen, [choice.chosen, choice.replica], choice.state
            source, replica = replace(source, head=chain.entries[-1].commit), choice.replica
            showing = {"source": {"path": None if source.path is None else str(source.path), **_names(chain.entries[-1])},
                       "left_out": [_names(e) for e in choice.left_out],
                       **({} if self._lost is None else {"damage": self._damage_shown(choice)})}
        reach, models, stated = Reach(reading), [], []
        unreadable = {digest: (position, digest) for position, digest in reach.unreadable}
        for digest in lost:
            if digest in unreadable:  # its set, where that can be read, is named by its own digest (HR29)
                stated.append(unreadable[digest])
                continue
            models.append(reach.set_named(digest))
            if models[-1] is None:
                raise EntryInvalid(f"{digest} is no entry that was read and puts a witness set in force, and no set that was "
                                   "reached: nothing is stated lost")
        wanted = self._wanted(kind, reading, models, witnesses, replica, stated)
        entries = chain.entries[: chain.readable_through + 1]
        record = with_id({
            "kind": kind, "schema": active_schema(entries), "actor": actor,
            "ruleset": record_ruleset(wanted.evidence["controls"]["ruleset"]),  # its citation, also of an adopted one
            "actor_class": "HUMAN", "frame": "ADMITTED", "target": None, "basis": [], "outcome": None, "reason": [],
            "supersedes": [], "binding": None, "governs": chain.genesis["governs"], "provenance": None, "refs": wanted.refs,
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "fields": wanted.fields})
        self._scan(record, lambda: chain, witnesses is not None)
        problems = wanted.problems(record, self.home.root)
        self._proposed(reading, wanted, problems if wanted.new is not None else [], source)
        # as the gate's look before the import, this one finds in the source the chains that only it has (HR28)
        with contextlib.nullcontext() if source is None or source.path is None else self._viewing(source):
            excused = reading.excused(actor, choice, source is None or source.path is None and self._lost is None)
        if not excused:
            approving = [entries] if source is None else [entries, choice.approving]
            if any(actor not in trust_roots(side).humans for side in approving):
                problems.append(f"{actor!r} is not a human key in force" + (" on both sides (HR14)" if source else ""))
            problems += reading.revoked(actor)
        problems += record_violations(record)
        if problems:
            raise EntryInvalid(f"the {kind} cannot be prepared: {problems}")
        self.signer()  # last, and before a person is asked to sign what could not be admitted (Phase H H7R1)
        head, own = entries[-1], sides[-1].entries[-1:]
        return PreparedRecovery(
            record, lifecycle_message(self.ledger_id, head.position + 1, head.digest, record), wanted.report, {
                "follows": _names(head), "replica": {**(_names(own[0]) if own else {}), "state": state},
                "abandoned": wanted.evidence["abandoned"], **{name: [
                    {**found, "deployment": deployment(WitnessModel.from_json(found["witnesses"]), self.home.root)}
                    for found in listed]
                    for name, listed in (("sets", wanted.sets), ("changes", wanted.reach.changes))},
                "replaces": wanted.replaces, "unreadable": wanted.reach.unreadable, "lifecycle": _lifecycles(reading),
                "faults": _faults(reading, choice), "excused": excused,
                "silent": [{"id": w.id, "kind": w.kind, "location": w.location} for w in reading.silent], **showing},
            source, wanted.scope)

    # -- a replica that is lost or damaged (Phase H HR31) -----------------------------------------------------------

    def _damage(self) -> str | None:
        """Why the replica is lost or damaged, or None: whether it reads as a chain of this ledger's genesis."""

        pin = self._pinned()
        if self.readers is None or pin is not None and pin.digest is None:
            return None
        try:
            chain = self.chain()
        except ChainRejected as why:
            return f"its chain cannot be read: {why}"
        if not chain.entries:
            return "its ledger ref names no commit that can be read" if os.path.lexists(self.repository) else \
                "its folder is not there"
        return None if same_ledger(chain, pin) else "it begins with another genesis than the one this home pins"

    @contextlib.contextmanager
    def _replacing(self, source: Source | None) -> Iterator[_Damaged | None]:
        """Where a ``source`` is named over a replica that is lost or damaged, everything inside is judged on a private view
        of that source, and on nothing in place, until :meth:`_put_in_place`. None where the replica is neither."""

        if source is None or self._lost is not None:
            yield self._lost
            return
        pin, why, folder = self._pinned(), self._damage(), self.repository
        begins = pin.digest if pin is not None else source.genesis if why is not None or source.genesis is None else \
            self.chain().entries[0].digest
        if source.genesis not in (None, begins):
            raise AdmissionHalted(f"in this home ledger {self.ledger_id} begins with the genesis {begins}, not with "
                                  f"{source.genesis}")
        if why is None:
            yield None
            return
        with contextlib.ExitStack() as held:
            held.callback(self.__dict__.update, {name: getattr(self, name) for name in (
                "repository", "trees", "retained_trees", "ancestry", "parents", "_view", "_lost")})
            try:
                lost = self._opened(source, pin, _Damaged(why, held))
            except (AdmissionHalted, ValueError, OSError, AppendFailed) as failed:
                raise AdmissionHalted(f"the replica is lost or damaged: {why}. It is not replaced: {failed}") from None
            try:
                yield lost
            except (Exception, resources.ResourceExhausted):
                if self._writing is not None:
                    discard_rebuilt(folder)
                raise

    def _opened(self, source: Source, pin: PinnedGenesis | None, lost: _Damaged) -> _Damaged:
        """Read what the damaged folder holds, open the views, and judge from now on where the source lies."""

        folder = self.repository
        if pin is None and source.genesis is None:
            raise AdmissionHalted(f"this home has no readable genesis of ledger {self.ledger_id}, so nothing says which copy is "
                                  "right. Give the digest of its genesis entry, from your own records, with --genesis")
        lost.files = stored_files(folder)
        if lost.files is not None:
            packs = unusable_packs(folder)
            if packs:
                raise AdmissionHalted(f"{'; '.join(packs)}. It may hold entries that nobody has seen. Repair it (git "
                                      "index-pack, git unpack-objects -r), or move the folder away")
            lost.torn, lost.ref = torn_packs(folder), stored_ref(folder, self.ledger_id)
            if (folder / "objects").is_dir():
                lost.remains = lost.held.enter_context(borrowing(folder / "objects"))
        if source.path is not None:
            lost.view = lost.held.enter_context(self._viewing(source))
        elif lost.remains is None:
            raise AdmissionHalted("its folder holds nothing to continue from: name another copy of the ledger with --from")
        else:
            lost.view = self._view = lost.remains
        lost.pin = pin
        if pin is None:
            entries = read_chain(lost.view, self.ledger_id, source.head).entries
            if not entries or entries[0].digest != source.genesis:
                raise AdmissionHalted(f"the source does not begin with the genesis {source.genesis}")
            lost.pin = PinnedGenesis.decode(PinnedGenesis.encode(entries[0]), self.ledger_id)
        lost.held.enter_context(self._reading_in(lost.view))
        self.repository, self._lost = lost.view, lost
        return lost

    @contextlib.contextmanager
    def _reading_in(self, repository: Path) -> Iterator[None]:
        """Trees, commit graph and parents are those of ``repository``."""

        before = {name: getattr(self, name) for name in ("trees", "retained_trees", "ancestry", "parents")}
        with self.readers(repository) as (trees, ancestry, parents):
            self.trees, self.retained_trees, self.ancestry, self.parents = trees, trees, ancestry, parents
            try:
                yield
            finally:
                self.__dict__.update(before)

    def _corrupt_in(self, chosen, imported: bool) -> bool:
        """:meth:`_corrupt` over the content that the source retains or, once ``imported``, the new repository."""

        try:
            with self._reading_in(self._lost.rebuilt) if imported else contextlib.nullcontext():
                return self._corrupt(chosen)
        except ValueError:
            return True

    def _remaining(self, reading: Reading) -> Lost:
        """The replica as what its folder still shows, beside ``reading``, the look at the chosen chain. Refused where the
        folder holds an entry that the chain has not: SSDS weighs none, for its place may not be known (HR31)."""

        lost, chosen = self._lost, reading.chain
        if lost.remains is None:
            return Lost(self.ledger_id, ref=lost.ref)
        ref, keys = lost.ref if is_commit(lost.ref) else None, lost.pin.keys
        off = {c.entry_commit for cps in reading.held.values() for c in cps if reading.off_chain(c.position, c.entry_digest)}
        found, broken = remnants(lost.remains, self.ledger_id, keys, ref, off)
        having = {e.digest for e in chosen.entries}
        others = {r.digest: r for r in found.values() if r.digest not in having}
        if others:  # one a record left behind counts too; if it had only the digest, it did not see what forbids going on
            own, _ = remnants(lost.view, self.ledger_id, keys, starts=[chosen.entries[-1].commit], every=False)
            having, named = having | {r.digest for r in own.values()}, reading.abandoned(found)
            others = {d: r for d, r in others.items() if d not in having and (d not in named or _forbidding(r))}
        if others:
            raise AdmissionHalted(self._still_there(chosen, list(others.values()), {r.digest for r in found.values()}))
        return Lost(self.ledger_id, ref=lost.ref, last=found.get(ref), broken=len(broken) + lost.torn)

    def _still_there(self, chosen, entries: list[Remnant], found: set[str]) -> str:
        """The refusal over ``entries`` that a damaged folder holds and the ``chosen`` chain has not, with the ways on.
        ``found`` are the digests of all that was looked at there."""

        said = ["its folder still holds what the chain to continue from has not: "
                f"{'; '.join(sorted(map(_remnant, entries)))}. Any of these may also be an entry that was cut short before "
                "it ever counted, which SSDS does not decide. Continue from a copy that has them"]
        newer, retiring = next((r for r in entries if newer_version(r.entry)), None), any(
            _said_of(r)[0].get("kind") == "LINEAGE_RETIREMENT" for r in entries)
        for end in self._whole_ends(chosen):
            way = f"its commit is {end[-1].commit}"
            if not retiring and newer is None:
                way = f"--head {end[-1].commit}, without --from, continues from there" \
                    if found <= {e.digest for e in end} else f"{way}. A person who repairs the folder can go on from there"
            said.append(f"Entry {end[-1].position} {end[-1].digest} of the replica reads whole, with all before it: {way}")
        if retiring:
            said.append("One of them retires the ledger: it is retired, and nothing continues it (§24.2)")
        if newer is not None:
            said.append(_NEWER.format(json.dumps(newer.position)))
        if not retiring and newer is None and all(r.entry for r in entries):
            said.append("Or a person who has read this list repairs the folder with Git, or moves "
                        f"{self.home.ledger_repository(self.ledger_id)} away: the replica is then a lost one")
        return f"the replica is damaged: {self._lost.why}, and {'. '.join(said)}"

    def _whole_ends(self, chosen) -> list[tuple[LedgerEntry, ...]]:
        """Each chain in the damaged folder that reads whole from the genesis on, as far as it does."""

        lost, ends = self._lost, {}
        found, _ = remnants(lost.remains, self.ledger_id, lost.pin.keys, every=True)

        def whole(remnant: Remnant) -> tuple[LedgerEntry, ...]:
            chain = self._side(chosen, remnant.commit, lost.remains)
            return () if chain is None else chain.entries[: chain.readable_through + 1]

        for commit in found.keys() - {r.parents[0] for r in found.values() if r.parents}:
            line = [found[commit]]
            while line[-1].parents and line[-1].parents[0] in found:
                line.append(found[line[-1].parents[0]])
            at = bisect_left(line, True, key=lambda remnant: bool(whole(remnant)))
            if at < len(line):
                entries = whole(line[at])
                ends[entries[-1].commit] = entries
        beneath = {e.commit for entries in ends.values() for e in entries[:-1]}
        return sorted((entries for commit, entries in ends.items() if commit not in beneath),
                      key=lambda entries: (entries[-1].position, entries[-1].digest))

    def _damage_shown(self, choice: Choice) -> dict[str, Any]:
        """What a person is told of the replica, and of what did not answer, before it is replaced."""

        lost, replica, reading = self._lost, choice.replica, choice.reading
        return {"why": lost.why, "ref": lost.ref, "broken_objects": replica.broken,
                "last": None if replica.last is None else {"position": replica.last.position, "digest": replica.last.digest},
                "silent": [{"id": w.id, "kind": w.kind, "location": w.location} for w in reading.silent],
                "unread": reading.unjudged, "new_home": self.home.pinned(self.ledger_id) is None, "aside": reading.aside}

    def _rebuilt(self, source: Source, choice: Choice, entry: Mapping[str, Any] | None = None,
                 objects: Mapping[str, bytes] | None = None) -> Any:
        """Tell what the replica is, and make the new repository beside it, with the record's ``entry`` where there is one."""

        self.damage = self._damage_shown(choice)
        self.tell(self.damage)
        try:
            self._lost.rebuilt, appended = rebuild(
                self.home.ledger_repository(self.ledger_id), self._lost.view, self.ledger_id, source.head,
                home=self.home.root, locks=(self._writing,), entry=entry, key=None if entry is None else self.key,
                objects=objects)
        except (AppendFailed, AppendRefused, ChainRejected, OSError) as why:
            raise AdmissionHalted(f"the ledger's new repository could not be made: {why}") from None
        return appended

    def _put_in_place(self, moving: Callable[[], Any], judged: Mapping[str, Any] | None = None, after: str = "") -> None:
        """Under the mark's lock, and over the old folder as it was first read: the note of a resolution that was
        ``judged``, then the names (HR11, HR31). From here on the ledger is the one in place."""

        lost, folder = self._lost, self.home.ledger_repository(self.ledger_id)
        with moving():
            try:
                if stored_files(folder) != lost.files:
                    raise AdmissionHalted("the ledger's folder changed while it was judged: nothing is replaced")
                if judged is not None:
                    self._note(judged, after)
                moved = replace_repository(folder)
            except OSError as why:
                raise AdmissionHalted(f"the ledger's repository is not replaced: {why}" + (
                    ". The next start finishes this or undoes it" if replacing(folder) else "")) from None
        self.damage["kept_as"] = None if moved is None else str(moved)
        lost.held.close()

    def _restored_over_lost(self, source: Source) -> Choice:
        """:meth:`restore` over a replica that is lost or damaged, up to the last rename."""

        choice = self._restorable(source)
        source = replace(source, head=choice.chosen.entries[-1].commit)
        self._rebuilt(source, choice)
        for _ in range(_CAS_ATTEMPTS):
            choice = self._restorable(source, imported=True)
            try:
                self._put_in_place(lambda: self._moving(choice.reading.mark, None))
                return choice
            except _MarkMoved:
                continue
        raise AdmissionHalted("the high-water mark kept moving under this restore (§23.4)")

    def _admit_over_lost(self, record: Mapping[str, Any], signature: str, source: Source,
                         objects: Mapping[str, bytes] | None, shown: Any) -> int:
        """:meth:`_admit_on_side` over a replica that is lost or damaged: the record follows the chosen chain in a new
        repository, with no second parent, and everything is judged again before that one is put in place (HR31)."""

        choice, wanted, entry, extended = self._judged_on_side(record, signature, source, objects, shown, False)
        head, notices = choice.chosen.entries[-1], self._notice_bytes(extended)
        source = replace(source, head=head.commit)
        with self._signing():
            self._appending(entry, wanted.objects, notices)
            appended = self._rebuilt(source, choice, entry, wanted.objects)
            choice, wanted, again, _ = self._judged_on_side(record, signature, source, objects, shown, True)
            if again != entry:
                raise AdmissionHalted("nothing is appended: what the entry must be changed while the source was imported")

            def placing(moving: Callable[[], Any]) -> Any:
                self._put_in_place(moving, entry["lifecycle"] if record["kind"] == "FORK_RESOLUTION" else None, head.digest)
                return appended

            return self.commit(entry, head, objects=wanted.objects, observed=None, evidence=choice.reading.mark,
                               fresh=wanted.new, source=source, notices=notices, placing=placing).position

    def _judged_on_side(self, record: Mapping[str, Any], signature: str, source: Source,
                        objects: Mapping[str, bytes] | None, shown: Any,
                        imported: bool) -> tuple[Choice, Wanted, dict[str, Any], Any]:
        """The ``record`` judged on the chain ``source`` names, its approval and its trial included: the choice, what the
        record must be, its entry, and that chain extended by it."""

        # until the import every look, the trial's too, finds in the source the chains that only it has (HR28)
        with self._finishing(), contextlib.nullcontext() if imported else self._viewing(source):
            choice = self._recordable(record["kind"], source, imported)
            chain, entries, lost = choice.chosen, choice.chosen.entries, self._lost is not None
            excused = self._excused(record, choice.reading, shown, choice, imported and not lost)
            self._approved(record, signature, entries[-1], trust_roots(entries).humans,
                           *([] if excused else [trust_roots(choice.approving).humans]))
            wanted, problems = self._matched(record, choice.reading, objects, choice.replica, excused)
            entry = self._lifecycle_entry(record, signature, None, entries, problems)
            extended = self._extended(chain, entry, wanted.objects, None if lost else choice.replica.entries[-1].commit)
            self._tried(record["kind"], extended, wanted.new, choice.reading, source)
        return choice, wanted, entry, extended

    def _admit_on_side(self, record: Mapping[str, Any], signature: str, obs: str | None, source: Source,
                       objects: Mapping[str, bytes] | None, shown: Any) -> int:
        """Append the recovery ``record`` after the last entry of the chain ``source`` names, and continue the ledger
        from there (Phase H HR14), under the writer's lock the caller holds. Everything, the approval and the trial
        included, is judged on the source where it lies; then it is imported, and everything is judged again. A step back
        (HR25) goes on from the replica's own chain, so there is nothing to import."""

        kind = record["kind"]
        if obs is not None:
            raise EntryInvalid("a recovery lifecycle entry carries obs = null (§22.1)")
        with self._replacing(source) as lost:
            if lost is not None:
                return self._admit_over_lost(record, signature, source, objects, shown)
        for imported in (False, True) if source.path is not None else (True,):
            choice, wanted, entry, extended = self._judged_on_side(record, signature, source, objects, shown, imported)
            chain, entries, replaced = choice.chosen, choice.chosen.entries, choice.replica.entries[-1].commit
            if not imported:
                source = replace(source, head=entries[-1].commit)
                read = {side.entries[-1].commit: side.through for side in choice.reading.sides}
                # a chain that is here already is not asked of the source, which need not have it
                self._import(source, [c for c in read if self._side(chain, c, self.repository) is None])
                for commit, through in read.items():
                    found = self._evidence(chain, commit)
                    if found is not None and found.readable_through < through:
                        raise AdmissionHalted(f"nothing is appended: the import brought the chain that ends at {commit}, "
                                              f"whose content could be checked only now, and it {_fault(found)}. The human "
                                              "who signed was not shown that: prepare the record again")
        try:
            return self.commit(entry, entries[-1], objects=wanted.objects, observed=None, evidence=choice.reading.mark,
                               replaced=replaced, fresh=wanted.new, source=source, notices=self._notice_bytes(extended),
                               judged=entry["lifecycle"] if kind == "FORK_RESOLUTION" else None).position
        except _MarkMoved:
            raise
        except AppendRefused as why:
            raise AdmissionHalted(str(why)) from None

    @staticmethod
    def _excused(record: Mapping[str, Any], reading: Reading, shown: Any, choice: Choice | None = None,
                 imported: bool = True) -> bool:
        """Whether the ``record``'s actor approves it by HR34: refused unless the human was ``shown`` the very entries that
        are excused now. Where none are, the ordinary rule goes on and says what it says without a list."""

        excused = reading.excused(record.get("actor"), choice, imported)
        if excused and shown != excused:
            raise EntryInvalid(_NOT_SHOWN.format(record["actor"]))
        return bool(excused)

    def _matched(self, record: Mapping[str, Any], reading: Reading, objects: Mapping[str, bytes] | None,
                 replica: Any, excused: bool) -> tuple[Wanted, list[str]]:
        """What the signed ``record`` must be, computed again over ``reading``, and why it is not that or its actor may
        not approve it (HR29), unless that one is ``excused`` (HR34). ``objects`` may hold its scope: it says which sets the
        human states lost, and the record's ``refs`` must name the scope that is computed from them (HR24)."""

        scope = next(filter(None, map(Scope.decode, (objects or {}).values())), None)
        if scope is not None and not set(scope.lost) <= set(reading.models):  # refused before a message names its witnesses
            raise AdmissionHalted("the scope states a set lost that nothing read names: it is not the scope that the gate "
                                  "computes (HR24)")
        wanted = self._wanted(record["kind"], reading, scope.lost if scope is not None else (), _set_in(record), replica,
                              scope.unreadable if scope is not None else ())
        problems = record_violations(record) + wanted.problems(record, self.home.root) \
            + ([] if excused else reading.revoked(record["actor"]))
        return wanted, problems

    def _tried(self, kind: str, extended, fresh: WitnessModel | None, reading: Reading | None = None,
               source: Source | None = None) -> None:
        """The trial of a recovery entry, the last of ``extended`` (F51; HR20). A retirement is asked for once more after
        it, of the witnesses of ``reading`` and of a ``fresh`` set too: one first seen now refuses the request whatever
        the trial says, which extends the chain and can read ``QUALIFIED`` over one (C-RET; HR12)."""

        before = replace(extended, entries=extended.entries[:-1])
        with self._refusing(), self._signing():  # the key before the look: the verdict needs no read after it
            trial, unwritable = self.trial_qualification(extended)
        self._unretired(before, [*lineage_witnesses(extended), *(reading.reports if reading is not None else ())], trial)
        if extended.entries[-1].position in noticed(extended) \
                and len(Notice.of(extended.entries[-1]).encode()) > NOTICE_BOUND:
            raise EntryInvalid(f"the notice of this {kind} would be larger than the {NOTICE_BOUND} bytes that are read "
                               "of one (H7R3)")
        unfit = self._unfit(fresh, source)
        if unfit:
            raise EntryInvalid(f"the witness set cannot be changed so: {'; '.join(unfit)}")
        _would_hold(kind, trial, extended.entries[-1].position, unwritable)

    def _refuse_ruleset(self, chain, record, signature, obs, why, referenced):
        """N1: one rejected ADMISSION, retained submitted body/policy, no capsule or diagnostic object."""
        head = chain.entries[chain.readable_through]
        identity = content_identity(record)
        retained = Retained((why.code,))
        expected = self._expected(chain.entries)
        rid = request_id({'record': record, 'signature': signature, 'ledger_id': self.ledger_id,
                          'base_position': head.position, 'head': head.digest, 'obs': obs})
        entry = self.admission_entry(head, obs, rid, 'REJECT', retained, [], [(identity, retained)], expected,
                                     retained=[identity])
        objects = {**why.objects, identity: canonical_json({k: v for k, v in record.items() if k != 'id'})}
        problems = entry_violations(entry)
        if problems:
            raise EntryInvalid(f'the adoption refusal would not verify: {problems}')
        appended = self.commit(entry, head, objects=objects, referenced=referenced, observed=obs)
        raise LifecycleRefused(appended.position, appended.digest, identity, why.code)

    def validate(self, request: Any, chain, entries, observed: str | None = None, support: Any = None):
        """Steps 1-3: the request-level reasons, the refused records with theirs, the records that passed their own
        checks, in order, the authentication, the refusals that leave the decision to the rest of the request
        (an ineligible adjudication), and, when the records were judged after the request's own transformation, the
        never-lost records' reading at the head instead: what passes and what is refused there, which a rejection
        salvages from (``None`` otherwise), and the transformation an integrating request names. Every record is
        checked whatever the request's own faults.

        ``observed`` is the reconciled head step 9 accepted (``E``, or an accepted equivalent publication: "``E``
        becomes ``obs``", §22.2; gate-lift plan R100), the head the trials and the adoption are read at; default
        ``E``. ``support`` is the chain's derivation when the caller holds it."""

        def head() -> str:
            return observed if observed is not None else self._expected(entries)

        self._one = None  # the principal's one-request path, as this validation decided it (R120, R121)
        self._integration_merits = set()
        reasons = set(request_problems(request))
        if over_bounds(request):
            return reasons | {"SCHEMA_BOUND"}, [], [], None, [], None, None  # no per-record work beyond the bounds
        records = request.get("records") if isinstance(request, Mapping) else None
        records = records if isinstance(records, list) else []
        refused: list[tuple[str, tuple[str, ...]]] = []
        alone: list[tuple[str, tuple[str, ...]]] = []  # refused alone: the decision rests on the rest
        passing: list[dict] = []
        salvage = None
        change = None  # the frame of the request's own transformation, when it exists (reading F27)
        integrating = None  # the X an integrating request names, recorded on a rejection on its merits (F35)
        if records or not reasons:
            support = support if support is not None else derive(chain, self.trees, ancestry=self.ancestry,
                                                                 parents=self.parents)
        else:
            support = None
        s = support.s if support is not None else None
        offers = self.fixture_offers and s is not None and s.h.ruleset(s.n)["system"] in JOINT_FIXTURE_SYSTEMS
        rules3 = s is not None and attention_active(s)  # R181's one predicate, supplied to step 1 (R185)
        if s is not None:
            known = set(s.records)
            revisions = {(u, s.h.view(k).rev(u)) for k in range(s.n + 1) for u in s.h.view(k).structure.units}
            seen_triples: list[set[tuple[str, str, str]]] = []

            def triples() -> set[tuple[str, str, str]]:
                """Every subject triple an admitted position held: computed once, on demand."""

                if not seen_triples:
                    seen_triples.append({(u, s.h.view(k).scope_id(u), s.h.view(k).rev(u)) for k in range(s.n + 1)
                                         for u, unit in s.h.view(k).structure.units.items() if unit.subject})
                return seen_triples[0]
            stored = {d for e in entries for d in e.objects}
            stored_objects = {d: o for e in entries for d, o in e.objects.items()}
            good = verified_objects(request.get("objects") if isinstance(request, Mapping) else None)[0]
            admitted_contexts = {}
            for rid_ in s.of_kind("TASK_RESULT"):
                if is_reattestation(s, s.record(rid_)):
                    continue  # R41: ordinary results compare only with ordinary producing contexts
                context, _ = producing_context(s, s.record(rid_))
                if context is not None:
                    admitted_contexts.setdefault(context[0], set()).add(context[1:])
            fixed = self._fixed_transformations(s, records)
            rebase_codes = self._rebase_frames(s, records, fixed)
            submitted = [x for x in (transformation_of(s, t) for t in s.submissions) if x is not None]
            schema = active_schema(entries)
            old_reissues = None
            for record in records:
                exception = False
                if schema == 2 and isinstance(record, dict) and record.get('schema') == 1 \
                        and record.get('kind') != 'TASK_RESULT' and never_lost(record):
                    # R2N1/R2N2: explicit kind/never-lost and original refusal <= m.
                    if old_reissues is None:
                        position = request.get('base_position')
                        old_reissues = retained(s.h, position, stored_objects) if type(position) is int \
                            and 0 <= position <= s.n else {}
                    citation = (record.get('provenance') or {}).get('reissue_of')
                    exception = isinstance(citation, str) and citation in old_reissues \
                        and refused_before_activation(entries, citation)
                version_code = record_version_code(record, schema, reissue=exception)
                if schema == 1:
                    # Frozen /1-/3 and unactivated /4: the complete baseline
                    # grammar, bounds and secret diagnostics, in their order.
                    own = record_problems(record, lambda r: record_violations(r, schema=1))
                else:
                    own = record_problems(record, record_violations)
                    if version_code:
                        # A version this system reads keeps the diagnostic of its own declared grammar beside the
                        # refusal (SD-291); an unread one has no grammar to judge by.
                        read = version_code == 'SCHEMA_UNSUPPORTED' and record['schema'] in range(1, schema)
                        own = [version_code, *(c for c in own if read or c != 'SCHEMA_RECORD')]
                if not own:  # step 1's human-decision content rules, given the /3 activation (R185)
                    own += content_ref_problems(record, rules3)
                if not own:
                    own += realization_shape(record) + custody_problems(record) + reading_shape(record)  # step 1
                    # (F78, F102, F106)
                if not own and record["kind"] == "GATE_DECISION" and record["outcome"] == "ACCEPT" \
                        and s.h.ruleset(s.n)["system"] == CUTOVER_RULESET:
                    # 7b0 slice 1 / N1r: system-known cross-field check, never a global schema change. An ACCEPT needs
                    # activated schema 2 and a source-complete core: a pre-source preview is refused by its marker.
                    if record["fields"]["qualification"] == "QUALIFIED" and not record["fields"].get("qualifying"):
                        own.append("SCHEMA_RECORD")
                    elif schema != 2 or unread_core({**stored_objects, **good}.get(record["target"]["core"])):
                        own.append("SCHEMA_UNSUPPORTED")
                if not own and (unread_target(record, offers=offers) or guarded_member(record, offers=offers)):
                    # L8e's step-2 gates (gate-lift plan R150-R160): a target its kind's step-2 reader would index
                    # by another shape, and each new member until its consumer, refused per record, before every
                    # reader below, so the record enters neither normal admission nor salvage (revision 140)
                    own.append("SCHEMA_UNSUPPORTED")
                if not own:
                    rid = record["id"]
                    if schema == 2 and record['kind'] in ('TASK_RESULT', 'HUMAN_DECISION'):
                        from ssds.derivation import missing_record_reference_codes as reference_codes
                        own += sorted(reference_codes(Workflow(support), record, {**stored_objects, **good}))
                        own += sorted(Workflow(support).coverage_requests.reference_codes(record))
                    if rid in known or any(p["id"] == rid for p in passing):
                        own.append("REF_DUPLICATE")
                    if referenced_records(record) - known - {p["id"] for p in passing}:
                        own.append("REF_RECORD")
                    named = transformation_named(record)
                    target = record["target"] if isinstance(record["target"], Mapping) else {}
                    rebase_code = rebase_codes.get(record["id"])
                    if rebase_code is not None:
                        own.append(rebase_code)  # a rebase frame step 2 does not admit (L4b; SD-164)
                    elif named is not None and named not in fixed or record["kind"] == "TASK_RESULT" and \
                            ("base" in target or "candidate" in target) and not submits(target) or \
                            named is not None and record["frame"] == "ADMITTED" or \
                            isinstance(record["frame"], Mapping) and set(record["frame"]) != {"transformation"} \
                            and record["id"] not in rebase_codes:
                        # §7.5: a record about a transformation declares its frame (review 23b487a N2); a rebase
                        # frame is step 5's (§6; review 193b654 B3)
                        own.append("REF_TRANSFORMATION")  # names no transformation a result fixes (4c-iii)
                    elif changes_content(s, record):
                        # a re-attestation cannot change content (the design I3; §4.1), even when the candidate it
                        # submits is fixed by an earlier result (same-family check S3)
                        own.append("REF_TRANSFORMATION")
                    elif record["kind"] == "TASK_RESULT" and submits(target) \
                            and self._rebase_identity(s, target, passing, submitted):
                        own.append("REF_REBASE_IDENTITY")  # the merge-branch rebase of a submitted X, or X of one (I5)
                    elif record["kind"] == "TASK_RESULT" and (record["target"].get("adopts") or []) \
                            and not result_adoptable(support, record["target"]["adopts"], records):
                        own.append("REF_ADOPTION")  # each element its key's current, adoptable delta (R32; S-8)
                    elif record["kind"] == "INTAKE_DISPOSITION" and "absorption" in target_type(record) \
                            and (code := foreign_disposition_code(s, record)) is not None:
                        # S-2 (gate-lift R162): a foreign change's disposition. Its branch only refuses; one that
                        # passes falls through to the chain's remaining checks, REF_REVISION included (revision 147)
                        own.append(code)
                    elif offers and record["kind"] in ("INTAKE_CLASSIFICATION", "INTAKE_DISPOSITION") \
                            and "offer" in target and (code := offer_intake_code(support, record)) is not None:
                        own.append(code)
                    elif offers and record["kind"] == "TASK_RESULT" and any(
                        admitted_offer_position(support, rid) is None
                        for rid in record["fields"].get("offers", ())
                    ):
                        own.append("REF_TARGET")
                    elif record["kind"] == "INTAKE_DISPOSITION" and not target_type(record) & ({"delta", "absorption", "offer"} if offers else {"delta", "absorption"}):
                        own.append("SCHEMA_UNSUPPORTED")  # an admitted offer's disposition: L8l's (R153)
                    elif record["kind"] == "INTAKE_DISPOSITION" and "delta" in target_type(record) \
                            and record["outcome"] != "ABSORB" \
                            and not s.delta_began(record["target"]["absorption"], tuple(record["target"]["key"])):
                        own.append("REF_TARGET")  # an intake object, at some position (catalogue §18.4; plan 4a)
                    elif record["kind"] == "INTAKE_DISPOSITION" and "delta" in target_type(record) \
                            and record["outcome"] == "QUARANTINE" \
                            and not set(record["fields"]["paths"]) <= s.delta_paths(
                                record["target"]["absorption"], tuple(record["target"]["key"])):
                        own.append("REF_TARGET")  # paths of its delta (catalogue §18.4; reading GR24)
                    elif record["kind"] == "REVIEW" and target.get("integrated") == "ITEM" \
                            and not item_level_target_ok(support, record):
                        own.append("REF_TARGET")  # the item revision's integrated result it judges (§3.4; L9c-R2)
                    elif record["kind"] == "RECONSTRUCTION_PROPOSAL" and "units" in target and (
                            not record["target"]["units"]
                            or len(set(record["target"]["units"])) != len(record["target"]["units"])):
                        own.append("REF_TARGET")  # it names the units it judges, each once (catalogue §3.4; GR30)
                    elif record["kind"] == "CHECK_EXECUTION" and not check_execution_ok(support, record):
                        own.append("REF_TARGET")  # its frame's candidate and a runner check its obligation names (R22)
                    elif record["kind"] == "PLAN_ACCEPTANCE" and not plan_acceptance_target_ok(s, record):
                        own.append("REF_TARGET")  # a plan, its objective and its items at the head (§11.2; C6)
                    elif record["kind"] == "INTAKE_CLASSIFICATION" and "offer" not in target \
                            and not classification_target_exists(s, record):
                        own.append("REF_TARGET")  # the target exists and matches (§8.3 step 2; plan §3.1 2c)
                    elif record["kind"] == "INTAKE_DISPOSITION" and "delta" in target_type(record) \
                            and record["outcome"] == "ABSORB" and not adoptable(support, record, records):
                        own.append("REF_DELTA")  # not the key's current delta, or an adverse one stands (F21)
                    elif referenced_revisions(record) - revisions - (fixed[named] if named is not None else set()):
                        own.append("REF_REVISION")  # a frame record's revisions may also be its frame's
                    # REJECT's three checks have one owner, including REF_TARGET precedence.
                    # Explicit LEDGER refs keep their inherited checks even when they alias the core.
                    required_objects = referenced_objects(record, gate_cores=(
                        s.h.ruleset(s.n)["system"] == CUTOVER_RULESET and record["outcome"] != "REJECT"))
                    if required_objects - stored - set(good):
                        own.append("REF_OBJECT")
                    if record['schema'] == 2 and record['kind'] == 'GATE_DECISION' and record['outcome'] == 'ACCEPT':
                        own.extend(gate_reference_diagnostics(Workflow(support), record, {**stored_objects, **good}))
                    own.extend(realization_references(record, s, known | {p["id"] for p in passing},
                                                      {**stored_objects, **good}))  # F97
                    own.extend(assessment_references(record, s, {p["id"]: p for p in passing}, support.a))  # F100, F109
                    if record["frame"] == "ADMITTED":  # a frame record's target is its frame's (§7.5)
                        units, pairs, named_triples = target_references(record)
                        if record["kind"] in ("ACCEPTANCE", "LEGACY_ACCEPTANCE"):
                            named_triples = set()  # step 3's own codes judge an acceptance's triple (SD-68)
                        if units - set(s.view.structure.units) or pairs - revisions or named_triples - triples():
                            own.append("REF_TARGET")  # the target exists (§8.3 step 2; review c80fc6a B1)
                        aimed = s.record(target["record"]) if target.get("record") in known else next(
                            (p for p in passing if p["id"] == target.get("record")), None)
                        if record["kind"] == "MATERIALITY_RECLASSIFICATION" and aimed is not None \
                                and aimed["kind"] not in (*REPORT_KINDS, "CHALLENGE"):
                            own.append("REF_TARGET")  # it reclassifies a report or a challenge (§15.2)
                        if record["kind"] == "LINEAGE_ATTESTATION" and not any(
                                r.get("id") == target.get("record") and isinstance(r.get("binding"), Mapping)
                                for r in records if r is not record):
                            # only a co-submitted attestation of a task-bound record classifies (§5.10 (a); F72;
                            # review 50954f9 N1)
                            own.append("REF_TARGET")
                        if record["kind"] == "CONTINUITY_ATTESTATION":  # one declaring a frame is REF_TRANSFORMATION
                            own.extend(attestation_references(record, known, passing, s.view.structure.units,
                                                              stored | set(good)))
                    context, codes = producing_context(s, record, binding=request.get("binding"))
                    own.extend(codes)
                    if context is not None and not codes:
                        reattesting = is_reattestation(s, record)
                        earlier = set(admitted_contexts.get(context[0], set()))
                        for p in passing:
                            if is_reattestation(s, p) and not reattesting:
                                continue  # R41: a re-attestation's key-only context never refuses an ordinary result
                            previous, _ = producing_context(s, p, binding=request.get("binding"))
                            if previous is not None and previous[0] == context[0]:
                                earlier.add(previous[1:])
                        if reattesting and any(key != context[2] for _, key in earlier) or \
                                not reattesting and earlier - {context[1:]}:
                            # a second producing context for one transformation (§7.1); a re-attestation's is X and
                            # its key, whatever the scope (R41's mixed comparison)
                            own.append("REF_PRODUCING_CONTEXT")
                if own:
                    refused.append((content_identity(record), gate_refusal(own)))
                else:
                    passing.append(dict(record))
        if not reasons and s is not None:  # step 2 at the request level, after step 1 passed
            position = request["base_position"]
            # the head at the request's own base_position, or an accepted equivalent publication of it (R100)
            if not 0 <= position <= s.n or not self._base_accepted(s.h, request["base_commit"], position):
                reasons.add("REF_BASE")
            if request["claims"]:
                obligations = {o.id for o in Workflow(support).task_workflow(request).obligations}
                reasons.update("REF_OBLIGATION" for c in request["claims"] if c not in obligations)
        auth = None
        if isinstance(request, Mapping) and s is not None:  # step 3's authentication of the binding
            stored = {d: o for e in entries for d, o in e.objects.items()}
            bindings = {f.record["binding"]["envelope"] for f in s.records.values()
                        if isinstance(f.record.get("binding"), Mapping) and f.record["binding"].get("envelope")}
            position = request.get("base_position")
            listed = retained(s.h, position, stored) if "REF_BASE" not in reasons and isinstance(position, int) \
                and not isinstance(position, bool) and 0 <= position <= s.n else {}
            auth = authenticate(request, passing, trust_roots(entries), s.n, stored_attestations(stored, bindings),
                                listed, reissued_tasks(entries), ruleset_at=s.h.ruleset, schema=active_schema(entries))
            reasons |= auth.reasons
            covered = {rid for rid, _ in auth.refused}
            refused += list(auth.refused)
            passing = [r for r in passing if r["id"] not in covered]
            if auth.ok and auth.request_signed and position != s.n and s.h.ruleset(s.n)["system"] in JOINT_FIXTURE_SYSTEMS \
                    and requests_human_carrier(passing):
                reasons.add("REF_BASE")
            if auth.ok and type(position) is int and 0 <= position <= s.n and "REF_BASE" not in reasons:
                # SD-200 is record-local: the same verified base can still support co-submitted reports.
                issue = None if auth.request_signed else auth.issued_at
                eligible = []
                for record in passing:
                    code = None
                    if record["kind"] == "RECONSTRUCTION_PROPOSAL" and "status" in record["fields"]:
                        code = reconstruction_reference_code(s, record["target"], position, issue_position=issue)
                    if code is None:
                        eligible.append(record)
                    else:
                        refused.append((record["id"], (code,)))
                passing = eligible
        carrier = None
        if offers and auth is not None and auth.ok:
            available = []
            collected = [(r.get("provenance") or {}).get("task") for r in passing
                         if r["kind"] == "INTAKE_OFFER" and r.get("actor_class") == "MACHINERY"]
            for record in passing:
                if record["kind"] == "INTAKE_OFFER":
                    code = "REF_INTAKE" if request.get("candidates") else self.offer_code(s, record, good)
                    if code is None and record.get("actor_class") == "MACHINERY" \
                            and collected.count((record.get("provenance") or {}).get("task")) > 1:
                        code = "REF_TARGET"  # one collection per task, also within one request (B2)
                    if code is not None:
                        refused.append((record["id"], (code,)))
                        continue
                available.append(record)
            passing = available
        if auth is not None and (auth.ok or auth.reissue):  # step 3's authorization (steps 4b-i, 4b-ii)
            withheld = None
            if "SCHEMA_REQUEST" in reasons:  # what is no list of names names nothing, and is refused for it already
                request = {**request, **{name: [v for v in request[name] if isinstance(v, str)]
                                         if isinstance(request.get(name), list) else []
                                         for name in ("claims", "candidates")}}
            adopting = bool(request.get("adopted_deltas")) or any(_absorbs(r) for r in passing)
            if adopting and request.get("candidates") or len(request.get("candidates") or []) > 1:
                reasons.add("SCHEMA_UNSUPPORTED")  # adoption with a candidate; one integration per request
                withheld = "SCHEMA_UNSUPPORTED"
            else:
                # the principal's one-request path (gate-lift plan R120, R121; the integration design I12): the
                # request's own result submits its candidate, bound to a COORDINATE or CONTRACT task
                one = principal_result(request, passing)
                envelope = request.get("binding")
                human = envelope.get("human") if isinstance(envelope, Mapping) else None
                if not reasons and auth.ok and auth.request_signed and isinstance(human, Mapping) \
                        and not request["claims"] and len(request["candidates"]) == 1 \
                        and requests_human_carrier(passing):
                    carrier = carrier_pair(Workflow(support), passing, request["candidates"][0], human["actor"])
                    if carrier is not None:
                        one = next(r for r in passing if r["id"] == carrier.result)
                if request.get("candidates") and one is None:  # an integrating request (§11.5): steps 3-4 on its
                    # frame (4c-iii); steps 1-8 run on Y in D_n[Y] at the reconciled head B_n (I6 (2)-(3); R96)
                    merit_context = {"integration_merits": self._integration_merits} \
                        if s.h.ruleset(s.n)["system"] in JOINT_FIXTURE_SYSTEMS else {}
                    reasons |= integration_codes(request["candidates"][0], support, request.get("binding"), head(),
                                                 **merit_context)
                    change = integration_frame(request["candidates"][0], support, head())
                    found = submitted_with(request["candidates"][0], support.s)
                    integrating = found[0] if len(found) == 1 else None  # a merit REJECT names X (F35; R107)
                    if integrating is not None:
                        reasons |= pending_codes(integrating, request.get("claims"), support)  # step 7 (R98)
                elif adopting:
                    elements = request.get("adopted_deltas")
                    if adopted_elements_ok(support.s, elements):  # else REF_ADOPTION, and no check reads its tree
                        change = adoption_frame(support.s, head(), elements)
                change = change if isinstance(change, Frame) and change.exists else None
                native_wait = (change is not None
                               and bool(reasons & {"ENACTMENT_MISSING", "ENACTMENT_CUTOVER", "ENACTMENT_RELEASE"})
                               and bool(unit_cutover_destinations(change))
                               or change is not None and bool(reasons & {"ENACTMENT_MISSING", "ENACTMENT_ROLLBACK"})
                               and bool(rollback_exits(change)))  # 7b-iii-R7: a refused exit is a non-merit wait
                if change is not None and staged_cutover_integrations(change):
                    change = None  # retain 7a-R8 outside the bounded D1-D4 build
                if change is not None and (("ENACTMENT_MISSING" in reasons and change.inherits_modes)
                                           or reasons & {"ENACTMENT_CUTOVER", "ENACTMENT_RELEASE"}
                                           or reasons & {"REF_INTAKE", "REF_REVIEW"}
                                           or reasons & {"ENACTMENT_ROLLBACK", "STRUCT_MODE_MIXED"}
                                           or self._integration_merits & {"REF_TARGET", "STALE_RETAINED"}):
                    change = None  # an unproved tenure start is never folded into the request trial
                refused_effect = change is not None and s.h.ruleset(s.n)["system"] == CUTOVER_RULESET \
                    and refused_native_effect(support, change)
                if refused_effect:
                    # 7b-i-R8, 7b-ii-R8, 7b-iii-R7/T16: a native effect its owner refuses never reaches the trial,
                    # whatever else refused the request first (a human-bound request for another's carrier returns
                    # AUTH_ENVELOPE before integration_codes reads the effect; review of cf56e0a6, B3;
                    # F-7BII-HUMAN-TRIAL-1)
                    change = None
                position = request.get("base_position")
                base = Workflow.historical(support.s.h, position) if "REF_BASE" not in reasons \
                    and isinstance(position, int) and 0 <= position <= s.n else None
                if base is not None:
                    base = base.task_workflow(request)
                before = passing
                currency = Currency(support, change)
                signed_base = position if base is not None and auth.request_signed else None
                legality = Legality(support, currency.locate, request_base_position=signed_base, request=request)
                legality.carried = frozenset(_task_of(r) for r in passing if r["kind"] == "TASK_RESULT") - {None}
                legality.candidates = tuple(request.get("candidates") or ())
                legality.defer_plan_change = one is not None  # R121: C8 is the integration's, the third step
                # R186: a /3 request's human-decision targets, classified once at the held head, for every round
                classification = legality.classification
                passing, more, ok, alone, last = self.authorized(request, passing, chain, entries, base, auth, change,
                                                                 (currency, legality), observed=observed, carrier=carrier,
                                                                 classification=classification)
                if ok:  # step 7's request-level checks, over what passed (Phase F steps 5b, 5d)
                    # REF_INTAKE and REF_REVIEW are members only as merits (a standing adverse named offer; a required
                    # offer path no review covers): no redundant OBLIGATION_PREDICATE_UNMET masks them (L8l).
                    target_refused = bool(self._integration_merits & {"REF_TARGET", "STALE_RETAINED",
                                                                      "STRUCT_MODE_MIXED", "REF_INTAKE", "REF_REVIEW"})
                    # A terminal carrier refusal has no integration on which to decide a discharge claim.
                    # A native effect refused on any path is likewise a suppressed integration (F-7BII-HUMAN-TRIAL-1).
                    cutover_wait = bool(reasons & {"ENACTMENT_CUTOVER", "ENACTMENT_RELEASE"}) or native_wait \
                        or refused_effect
                    after = None if target_refused or cutover_wait else last
                    # A suppressed integration has no post-integration discharge
                    # predicate to test. The other claim/legality checks still run.
                    if after is None and request.get("claims") and not target_refused and not cutover_wait:
                        empty = self.admission_entry(entries[-1], head(), request_id(request), "ACCEPT", (), [], (),
                                                     head())
                        after = self.trial(chain, empty, auth.objects, change)
                    reasons |= legality.request_codes(request, passing, after)
                    reasons |= coupling_codes(before)  # R119, step 3's authorization (R121's first step)
                    if not request.get("candidates"):
                        reasons |= contract_candidate_codes(passing, last, held=support)  # R124's case A
                if one is not None:
                    if carrier is None:
                        alone = retained_alone(alone)
                    elif alone or one["outcome"] != "COMPLETE":
                        reasons.add("CONFORMANCE_RESULT")  # R128: their bytes kept, read by the route predicate
                refused += more + alone
                if one is not None and ok and not reasons and not blocking(refused, alone):
                    # R121's second and third steps; the first (every records-only check) has just passed
                    step = self._one_request(request, one, passing, alone, last, chain, entries, base, auth, support,
                                             legality, head(), observed, carrier=carrier)
                    reasons |= step.reasons
                    refused += step.refused
                    alone += step.alone
                    passing = step.passing
                    if step.last is not None:
                        last = step.last
                    change = step.change
                    self._one = step
                if change is not None and one is None:
                    # a rejection admits never-lost records at the head (§8.3 step 6), so their own step-3 and step-5
                    # checks are read there, not after a transformation the rejection never applies (F27)
                    kept, out, _, out_alone, _ = self.authorized(request, [r for r in before if never_lost(r)], chain,
                                                                 entries, base, auth, observed=observed,
                                                                 classification=classification)
                    salvage = (kept, out + out_alone)
                if last is not None and last.grows_a_cycle(support):
                    reasons.add("CYCLE_SUPPORT")  # step 5: the static support graph gains or grows a cycle (F24)
                if not ok:
                    reasons.add("AUTH_ENVELOPE")
                    withheld = "REF_BASE" if base is None else "AUTH_ENVELOPE"
                if adopting:  # a records-only adoption (4c-iv; SD-69), judged on what passed step 3 (review 193b654)
                    named = {(r["target"]["absorption"], tuple(r["target"]["key"])) for r in passing if _absorbs(r)}
                    reasons |= adoption_codes(support.s, head(), request.get("adopted_deltas"),
                                              named, support)
            if withheld is not None:  # no record passes step 3: each never-lost one is recorded as refused (step 6)
                refused += [(r["id"], (withheld,)) for r in passing if never_lost(r)]
                passing = [r for r in passing if not never_lost(r)]
                auth = replace(auth, ok=False)
                salvage = None
        if not reasons and not blocking(refused, alone) and gated(request, records, support, change, carrier=carrier, offers=offers):
            reasons.add("SCHEMA_UNSUPPORTED")  # what Phase F does not yet accept: fail closed (§8.3 step 1; 6c)
        return reasons, refused, passing, auth, alone, salvage, integrating

    def _one_request(self, request: Mapping[str, Any], one: Mapping[str, Any], passing: list[dict], alone: list,
                     last: Any, chain, entries, base, auth, support: Any, legality: Legality, head: str,
                     observed: str | None, *, carrier: HumanCarrier | None = None) -> "OneRequest":
        """R121's second and third steps on the principal's one-request path, once its first step (every check the
        request meets as a records-only request, R119's coupling included) has passed. ``last`` is that records-only
        trial at ``B_n``, R120's pre-trial: the integration's reads take ``X`` from it, its submitting result's task
        the enactment.

        2. **Step 7's result-caused refusals**, decided records-only: a result-only ``HARD`` template's ``INCOMPLETE``
           or ``DISCREPANCY`` and a memory uncertainty step 7 does not accept (refused alone in the first step), a
           route-1 uncertainty, and a non-``COMPLETE`` outcome, whose ``AMEND`` and passing judgments are refused
           ``CONFORMANCE_RESULT`` here (an ``AMEND`` has no integrable plan change then; re-check N11). The entry is
           ``ACCEPT`` with ``integrates`` null and no ``C_n``; the integration checks are not evaluated.
        3. **Otherwise, the integration:** C8 (tightened, R119), the checks only an integration meets
           (``integration_codes`` on the pre-trial: R118's write scope, ``AUTH_PROTECTED``, ``ENACTMENT_MISSING``,
           ``CYCLE_SUPPORT``, C34's plan check, step 8; no ``REVIEW(X)`` precedes it, R120), then the final trial with
           the integration, as built, where an ``AMEND`` bound to an adverse plan-acceptance coordination must have
           changed its condition (``Legality.condition_codes``; SD-183, R136). A refusal rejects the whole request,
           ``integrates`` null (``X`` was never admitted, so F35 is not read)."""

        workflow = Workflow(last)
        c = workflow.conformance(one["id"])
        caused = any(tuple(why) == ("CONFORMANCE_RESULT",) for _, why in alone) \
            or any(h.cls in ("INCOMPLETE", "DISCREPANCY") for h in c.result_only)  # F30's, with or without a decision
        refused: list[tuple[str, tuple[str, ...]]] = []
        added: list[tuple[str, tuple[str, ...]]] = []
        if one.get("outcome") != "COMPLETE":
            added = [(r["id"], RETAINED) for r in passing
                     if not never_lost(r) and (passing_record(r) or r["kind"] in PRINCIPAL_DECISIONS)]
            caused = True
        elif c.uncertainty is not None and c.route == 1:
            caused = True  # a route-1 uncertainty is accepted only through REVIEW(X)'s template 5 (SD-181)
        if caused:
            if carrier is not None:
                return OneRequest({"CONFORMANCE_RESULT"}, [], [], passing, None, None, False, last)
            gone = {rid for rid, _ in added}
            return OneRequest(set(), added, added, [r for r in passing if r["id"] not in gone], None, None, True,
                              None)
        candidate = request["candidates"][0]
        if principal_system(one) == "CONTRACT" and c.clean and c.uncertainty is None \
                and contract_offer_stage(last, one, head, held=support):
            return OneRequest(set(), [], [], passing, last, None, True, None)
        checking = Legality(support, legality.locate, request=request)
        checking.candidates = tuple(request.get("candidates") or ())
        checking.classification = legality.classification  # fixed per request (R186)
        refused = [(r["id"], ("OBLIGATION_PLAN_CHANGE_MISSING",)) for r in passing
                   if r["kind"] == "COORDINATION_DECISION" and r.get("outcome") == "AMEND"
                   and checking.plan_change_codes(r, last)]  # C8, tightened (R119)
        reasons = integration_codes(candidate, last, request.get("binding"), head, one_request=True, held=support)
        if refused or reasons:
            return OneRequest(reasons, refused, [], passing, None, None, False, last)
        frame = integration_frame(candidate, last, head)
        currency = Currency(support, None)  # every record read in its declared frame, as the first step read it
        final = Legality(support, currency.locate, request_base_position=legality.request_base_position,
                         request=request)
        final.carried, final.candidates = legality.carried, checking.candidates
        final.classification = legality.classification  # fixed per request (R186)
        kept, more, ok, out, after = self.authorized(request, passing, chain, entries, base, auth, frame,
                                                     (currency, final), observed=observed, carrier=carrier,
                                                     classification=legality.classification)
        if not ok or more or out or after is None:  # anything refused after the integration rejects the request
            return OneRequest({"AUTH_ENVELOPE"} if not ok else set(), list(more) + list(out), [], passing, None,
                              None, False, last)
        refused = [(r["id"], ("OBLIGATION_PLAN_CHANGE_MISSING",)) for r in kept
                   if r["kind"] == "COORDINATION_DECISION" and r.get("outcome") == "AMEND"
                   and final.condition_codes(r, after)]  # SD-183's condition, on the final trial (R136)
        if refused:
            return OneRequest(set(), refused, [], passing, None, None, False, last)
        reasons = final.request_codes(request, kept, after)
        if after.grows_a_cycle(support):
            reasons.add("CYCLE_SUPPORT")
        return OneRequest(reasons, [], [], kept if not reasons else passing, after, frame, False, last)

    def offer_review_codes(self, chain: Any, record: Mapping[str, Any], trial: Support, head: str) -> set[str]:
        x = record["target"].get("transformation")
        if not x or not trial.s.of_kind("INTAKE_OFFER"):
            return set()
        prior = self._history(chain)
        held = Support(State(prior, prior.last))
        transformation = transformation_of(held.s, x)
        if transformation is None:
            return set()
        frame = integration_frame(transformation.candidate, held, head)
        if not isinstance(frame, Frame):
            return set()
        rid = Workflow(held).submitting_result(x)
        check = integration_offer_check(held, frame, held.s.record(rid))
        return set() if offer_review_accepts(trial, check, record["id"]) else {"REF_REVIEW"}

    def offer_code(self, state: Any, record: Mapping[str, Any], objects: Mapping[str, bytes]) -> str | None:
        if record["frame"] != "ADMITTED":
            return "REF_INTAKE"
        target = record["target"]
        if record["actor_class"] == "MACHINERY":
            if dispatcher_collection(state, record, objects) is None:
                return "REF_TARGET"
        elif record["actor_class"] != "HUMAN":
            return "REF_INTAKE"
        if record["actor_class"] == "HUMAN":
            self._make_available(target["commit"])
        if record["actor_class"] == "HUMAN":
            correct_base = human_offer_base(state.h, state.n, target["commit"]) == target["base"]
        else:
            correct_base = state.h.parents is not None and state.h.parents(target["commit"]) == (target["base"],)
        if not correct_base:
            return "REF_BASE"
        try:
            offered = state.h.trees(target["commit"])
            base = state.h.trees(target["base"])
        except (LookupError, RuntimeError, OSError, ValueError):
            return "REF_INTAKE"
        if record["actor_class"] == "MACHINERY" and snapshot_secret_detected(base, offered):
            return "SECRET_DETECTED"
        if record["actor_class"] == "MACHINERY":
            if offered == base:
                return "REF_INTAKE"
            self._make_available(target["commit"])
        return None

    def _base_accepted(self, history: History, base: str, position: int) -> bool:
        """``REF_BASE``'s test (§8.3 step 2; gate-lift plan R100): ``base_commit`` is the head at the request's own
        ``base_position``, or an equivalent publication of it ``publication.accepts`` accepts there. A stale base is
        admissible as built. ``base_commit`` is the request's own claim, not the ledger's observation: where its
        equivalence cannot be decided it is unproven, and the request is refused ``REF_BASE`` (an untrusted base
        never makes Admission raise; the author's review of L7c's build), unlike the fold's own entries (R100)."""

        expected, pending = history.expectation(position)
        if base != expected and pending is not None:
            self._make_available(base)  # its evidence, where the product repository holds it (L7c's checks, K3)
        return publication_accepts(history, base, position) is True

    def _make_available(self, commit: str) -> None:
        """Import ``commit`` into the ledger repository when the product repository holds it, so the ledger's graph
        can place a request's own base (R95's retention boundary). Nothing when it is malformed or absent there: the
        decision then refuses it, as unproven. A dangling object it leaves is unreachable from any entry, harmless."""

        if self.product is None or not is_commit(commit):  # validated before any Git call (Manual §25.4)
            return
        try:
            import_commits(self.repository, self.product, [commit], home=self.home.root)  # gated (GR58)
        except AppendUnavailable as exc:  # Git could not start, or failed on a history the product can walk: no answer
            # about the base, so Admission halts and the request stays queued (L7c's re-check, Codex M1; §22.4 fail
            # closed; Phase H H9R5)
            raise AdmissionHalted(f"the base {commit} could not be fetched from the product repository: {exc}") \
                from None
        except AppendFailed:
            return

    def cascade(self, records: list[dict], chain) -> tuple[list[dict], list[tuple[str, tuple[str, ...]]]]:
        """Records that name only records existing (admitted before, or kept with them) and only transformations a
        result fixes there (a co-submitted result refused fixes nothing; review 23b487a B1), to a fixed point; the
        rest refused ``REF_RECORD`` or ``REF_TRANSFORMATION`` (§8.3 steps 2, 6 and 9; reading F40)."""

        state = derive(chain, self.trees, ancestry=self.ancestry, parents=self.parents).s
        known = set(state.records)
        fixed_before = set(state.submissions) | {x for x in state.h.rebases_through(state.n)
                                                if transformation_of(state, x) is not None}
        kept: list[dict] = list(records)
        drops: list[tuple[str, tuple[str, ...]]] = []
        while True:
            ids = {r["id"] for r in kept}
            dangling = [r for r in kept if referenced_records(r) - known - ids]
            fixed = fixed_before | {r["target"]["transformation"] for r in kept
                                    if r["kind"] == "TASK_RESULT" and submits(r["target"])}
            # a rebase frame kept fixes X' only while its X is fixed among what is kept (L4b check B2)
            fixed |= {r["frame"]["transformation"] for r in kept if isinstance(r["frame"], Mapping)
                      and "rebases" in r["frame"] and r["frame"]["rebases"] in fixed}
            unfixed = [r for r in kept if r not in dangling
                       and transformation_named(r) is not None and transformation_named(r) not in fixed]
            if not dangling and not unfixed:
                return kept, drops
            kept = [r for r in kept if r not in dangling and r not in unfixed]
            drops += [(r["id"], ("REF_RECORD",)) for r in dangling]
            drops += [(r["id"], ("REF_TRANSFORMATION",)) for r in unfixed]

    def _fixed_transformations(self, s: Any, records: list) -> dict[str, set[tuple[str, str]]]:
        """Each transformation this request's records name that an admitted or co-submitted result fixes (§7.1),
        with the revisions its frame at the head holds (``B``, ``C`` and ``M_n(X)``, each under the frame's
        structure). A result fixes ``X`` only when it submits it: ``id(X)`` is §7.1's identity of what it names,
        ``B`` an admitted head and ``C`` readable."""

        heads = {s.h.head(k) for k in range(s.n + 1)}
        found: dict[str, Any] = {}
        for rid in s.of_kind("TASK_RESULT"):
            target = s.record(rid)["target"]
            if submits(target):
                found.setdefault(target["transformation"], target)
        for record in records:
            if isinstance(record, Mapping) and record.get("kind") == "TASK_RESULT" and submits(record.get("target")) \
                    and not changes_content(s, record):
                # a content-changing re-attestation fixes nothing it alone would fix, so every record naming only
                # that transformation is refused REF_TRANSFORMATION with it (the step-2 branch refuses the result)
                found.setdefault(record["target"]["transformation"], record["target"])
        named = {transformation_named(r) for r in records if isinstance(r, Mapping)} - {None}
        out: dict[str, set[tuple[str, str]]] = {}
        for x in named & set(s.h.rebases_through(s.n)):  # an admitted rebase X' of a submitted X is fixed (L4b; check B2)
            rebase = transformation_of(s, x)  # None unless its X is submitted
            if rebase is None:
                continue
            try:
                frame = Frame(s.h, s.n, rebase, s.enactment(x))
                views = [frame.base_view, frame.candidate_view] + ([frame.view] if frame.merged is not None else [])
            except Exception:  # an unreadable tree fixes nothing, as for a submitted X
                continue
            out[x] = {(u, v.rev(u)) for v in views for u in v.structure.units}
        for x, target in found.items():
            if x not in named:
                continue  # only the transformations this request names are judged: frames built lazily (review 23b487a)
            if target["base"] not in heads:
                continue
            try:
                self.trees(target["candidate"])
            except Exception:  # an unreadable candidate fixes nothing
                continue
            adopts = tuple((tuple(a["key"]), a["value"]) for a in target.get("adopts") or [])
            frame = Frame(s.h, s.n, Transformation(x, target["base"], target["candidate"], adopts), None)
            views = [frame.base_view, frame.candidate_view] + ([frame.view] if frame.merged is not None else [])
            out[x] = {(u, v.rev(u)) for v in views for u in v.structure.units}
        return out

    @staticmethod
    def _as_transformation(target: Mapping) -> Transformation:
        return Transformation(target["transformation"], target["base"], target["candidate"],
                              tuple((tuple(a["key"]), a["value"]) for a in target.get("adopts") or []))

    def _rebase_identity(self, s: Any, target: Mapping, passing: list, submitted: list | None = None) -> bool:
        """``REF_REBASE_IDENTITY`` for a result submitting ``target``: against every admitted submission and every
        earlier co-submitted one that passed, in either order (the integration design I5; L4b)."""

        if submitted is None:
            submitted = [x for x in (transformation_of(s, t) for t in s.submissions) if x is not None]
        pool = submitted + [self._as_transformation(p["target"]) for p in passing
                            if p["kind"] == "TASK_RESULT" and submits(p["target"])]
        return rebase_identity_refused(self._as_transformation(target), pool, self.trees, s.h.manifest_path,
                                       self.ledger_id, self.parents)

    def _rebase_frames(self, s: Any, records: list, fixed: dict[str, set[tuple[str, str]]]) -> dict[str, str | None]:
        """Step 2 on each record declaring a rebase frame ``{transformation: X', base: B', candidate: C', adopts: A',
        rebases: X}`` (catalogue §8.3 step 2; the integration design I5; gate-lift plan §4.6, L4b, checks B5, RB2,
        RRB3). Record id -> ``None`` when admitted (``X'`` is then added to ``fixed``), or its refusal code. It is
        admitted iff ``X'``'s field is ``id(B', C', A')`` and differs from ``id(X)``, ``B'`` is an admitted head,
        ``X`` is submitted (and not integrated, unless the record is never-lost), ``icommit(X, B')`` is the merge
        branch with ``C'`` its commit and ``tree(C')`` its merged tree, and ``A' = A``. ``A ≠ ∅`` is refused
        ``SCHEMA_UNSUPPORTED`` until A12 (SD-161)."""

        heads = {s.h.head(k) for k in range(s.n + 1)}
        out: dict[str, str | None] = {}
        for record in records:
            frame = record.get("frame") if isinstance(record, Mapping) else None
            if not isinstance(frame, Mapping) or "rebases" not in frame:
                continue
            shape = (lambda r: record_violations(r, schema=1)) if s.h.schema(s.n) == 1 else record_violations
            if record_problems(record, shape) or content_ref_problems(record, attention_active(s)):
                continue  # step 1 refuses it first (L4b check B1; R185's content rules): only a well-formed frame is
                # judged here
            code = self._rebase_frame_code(s, record, frame, heads, records, fixed)
            out[record["id"]] = code
            if code is None:
                rebase = Transformation(frame["transformation"], frame["base"], frame["candidate"],
                                        tuple((tuple(a["key"]), a["value"]) for a in frame["adopts"]), frame["rebases"])
                f = Frame(s.h, s.n, rebase, s.enactment(frame["rebases"]))
                views = [f.base_view, f.candidate_view] + ([f.view] if f.merged is not None else [])
                fixed[rebase.id] = {(u, v.rev(u)) for v in views for u in v.structure.units}
        return out

    def _rebase_frame_code(self, s: Any, record: Mapping, frame: Mapping, heads: set, records: list,
                           fixed: dict[str, set[tuple[str, str]]]) -> str | None:
        x = transformation_of(s, frame["rebases"])
        if x is None and frame["rebases"] in fixed:
            # fixed by a co-submitted result exactly as ``_fixed_transformations`` fixes one (§7.1: B an admitted
            # head, C readable); its own fate is cascade's, which drops X' with it (L4b check B2)
            x = next((Transformation(r["target"]["transformation"], r["target"]["base"], r["target"]["candidate"],
                                     tuple((tuple(a["key"]), a["value"]) for a in r["target"].get("adopts") or []))
                      for r in records if isinstance(r, Mapping) and r.get("kind") == "TASK_RESULT"
                      and submits(r.get("target")) and r["target"]["transformation"] == frame["rebases"]), None)
        if x is None or x.rebases is not None or s.h.rebased(frame["transformation"], s.n) not in (None, x.id):
            return "REF_TRANSFORMATION"  # X submitted, and X' declares no other transformation's rebase
        base, candidate, adopts = frame["base"], frame["candidate"], frame["adopts"]
        if frame["transformation"] != transformation_id(base, candidate, adopts) or frame["transformation"] == x.id:
            return "REF_TRANSFORMATION"  # X''s field is id(B', C', A'), never id(X) (check B5)
        if base not in heads:
            return "REF_TRANSFORMATION"  # B' an admitted head
        if s.enactment(x.id) in s.integrated and not never_lost(record):
            return "REF_TRANSFORMATION"  # a passing record for an integrated X (check RRB3)
        if tuple((tuple(a["key"]), a["value"]) for a in adopts) != x.adopts:
            return "REF_TRANSFORMATION"  # A' = A
        if x.adopts:
            return "SCHEMA_UNSUPPORTED"  # an adopting rebase frame waits for A12 (SD-161; I11)
        try:
            spec = icommit_spec(x, base, self.trees, s.h.manifest_path, self.ledger_id)
            merged = self.trees(candidate) if spec is not None and spec.rebase else None
        except Exception:  # an unreadable tree has no spec
            return "REF_TRANSFORMATION"
        if spec is None or not spec.rebase or spec.commit != candidate or merged is None \
                or dict(merged.items()) != dict(spec.tree.items()):
            return "REF_TRANSFORMATION"  # the merge branch only, C' = icommit(X, B'), tree(C') the pinned merge (N9)
        return None

    def authorized(self, request: Mapping[str, Any], passing: list[dict], chain, entries, base, auth, change=None,
                   checks: tuple = (), observed: str | None = None, *, carrier: HumanCarrier | None = None,
                   classification: Any = None):
        """Authorize the records in the trial extension of their own request (reading F10), in the state after the
        request's own transformation when ``change`` is its frame (reading F27), with the per-record ``checks`` of
        steps 6-7 (``codes(record, trial)``) joining each round's refusals (reading F10; steps 4e-ii, 5b), removing
        each refused
        record and rebuilding the trial until none is refused (at most once per record). Returns the records
        still passing, the refusals, whether the envelope's obligation and role hold, the records refused alone, and
        the final trial, which step 5's request-level check reads (``None`` when no record passes).

        Each trial entry observes ``observed`` (default ``E``) and is based on it: ``E``, or an equivalent publication
        ``publication.accepts`` accepts (gate-lift plan R100), so the trial is the entry step 9 would append; any
        other is refused before a trial is built."""

        refused: list[tuple[str, tuple[str, ...]]] = []
        alone: list[tuple[str, tuple[str, ...]]] = []
        head = entries[-1]
        expected = self._expected(entries)
        if observed is not None and observed != expected:
            if not self._observation(self._history(chain), observed):
                raise AdmissionHalted(f"a trial entry observing {observed}: neither the expected head {expected} nor "
                                      f"an accepted equivalent publication (§22.2; R100)")
            expected = observed
        good = verified_objects(request.get("objects"))[0]
        gate_cores = any(r["kind"] == "GATE_DECISION" for r in passing) and \
            self._history(chain).ruleset(head.position)["system"] == CUTOVER_RULESET
        last = None
        while passing:
            entry = self.admission_entry(head, expected, request_id(request), "ACCEPT", (), passing, (), expected)
            objects = {d: good[d] for r in passing for d in referenced_objects(
                r, gate_cores=gate_cores, available_objects=self._history(chain).objects | good)
                       if d in good} | auth.objects
            present = {r["id"] for r in passing}
            pair = carrier if carrier is not None and {carrier.result, carrier.amendment} <= present else None
            last = self.trial(chain, entry, objects, change, carrier=pair) if pair is not None else \
                self.trial(chain, entry, objects, change)
            # R186: a /3 request's classification; under /1 and /2 the call is the baseline's, R30 for every HD
            result = authorize(request, passing, last, base, auth.retained) if classification is None else \
                authorize(request, passing, last, base, auth.retained, classification=classification)
            if not result.ok:
                return passing, refused, False, alone, last
            refusals = dict(result.refused)
            for record in passing:
                more = set().union(*(check.codes(record, last) for check in checks)) if checks else set()
                if checks and gate_cores and record["kind"] == "GATE_DECISION":
                    more |= gate_reject_salvage_codes(record, checks[0], last) if record["outcome"] == "REJECT" \
                        else gate_accept_codes(record, checks[0], last)
                more |= review_minimum_codes(record, last)
                if not more and record["kind"] == "REVIEW" and record["outcome"] == "PASS":
                    more |= self.offer_review_codes(chain, record, last, expected)
                if more:
                    refusals[record["id"]] = gate_refusal(set(refusals.get(record["id"], ())) | more)
            later = [] if refusals or result.alone else conformance_alone(passing, last)  # step 7, 5c
            if not refusals and not result.alone and not later:
                break
            gone = set(refusals) | {rid for rid, _ in result.alone + tuple(later)}
            refused += list(refusals.items())
            alone += list(result.alone) + later
            passing = [r for r in passing if r["id"] not in gone]
            last = None
        return passing, refused, True, alone, last


def review_minimum_codes(record: Mapping[str, Any], support: Any) -> set[str]:
    """SD-244 (G2 revision 11 row 3): a passing work review's minimum, in its admitting trial.
    The same fixed-target W/containment readers serve discharge and the item predicate (SD-46,
    Manual §5.10 (b)). Adverse and subject judgments are outside C; pre-C records remain readable.
    """

    if record["kind"] != "REVIEW" or record["outcome"] != "PASS":
        return set()
    target = record["target"]
    w = Workflow(support)
    if "transformation" in target:
        covers = w.covers_outputs(record["id"], target["transformation"])
    elif target.get("integrated") == "ITEM":
        covers = w.covers_judged_content(record["id"])
    else:
        return set()
    return set() if covers else {"REVIEW_BASIS_MINIMUM"}


def _absorbs(record: Mapping[str, Any]) -> bool:
    """An ``ABSORB`` disposition of a quarantined delta: an adoption (§18.4)."""

    return record.get("kind") == "INTAKE_DISPOSITION" and record.get("outcome") == "ABSORB" \
        and "delta" in target_type(record)


def _writable(witness: FileWitness | GitWitness, ledger_id: str) -> bool:
    """Whether this host can write a witness that answered: its folder for the ledger, which no write makes (H3R8), or its
    objects and the way to the ledger's ref, where nobody holds the lock of that ref (H3R10). It writes nothing."""

    try:
        if isinstance(witness, GitWitness):
            ref = witness.root / witness_ref(ledger_id)
            way = next(folder for folder in ref.parents if folder.is_dir())
            return not os.path.lexists(f"{ref}.lock") and all(os.access(folder, os.W_OK | os.X_OK) for folder in (
                witness.root / "objects", witness.root / "refs", way))
        folder = witness.directory(ledger_id)
        return folder.is_dir() and os.access(folder, os.W_OK | os.X_OK)
    except OSError:
        return False


#: The recovery gate (reading F50): the qualification states each recovery-tier kind is admitted in. A state with
#: ``+PROVISIONAL`` admits the kind only over a provisional entry. A kind with no admissible state is refused, and
#: nothing is admitted under ``RETIRED``, or in place under ``INTEGRITY_HALT``: §5.7's route is a restore, or a record on
#: another side, which a step back is too (Phase H HR28).
RECOVERY_STATES: dict[str, frozenset[str]] = {
    "LINEAGE_RETIREMENT": frozenset({"QUALIFIED"}),  # through the settled held head (7a)
    "LEDGER_LOSS": frozenset({"ROLLBACK", "FORK", "UNQUALIFIED"}),  # 7c
    "FORK_RESOLUTION": frozenset({"FORK", "ROLLBACK"}),  # 7d: a proved-never-admitted loss reads ROLLBACK
    "WITNESS_SET_REDESIGNATION": frozenset({"QUALIFIED", "QUALIFIED+PROVISIONAL", "UNQUALIFIED"}),  # 7e
    "REPLICA_REDESIGNATION": frozenset(),  # 7g
}
#: Why nothing is abandoned over an entry that this host appended last and may still complete.
_INTERRUPTED = ("a crash interrupted the last entry: the next ordinary start completes it, and nothing need be abandoned "
                "(§22.4)")
#: Why a key that was retired or replaced does not approve by HR34 what its human was not shown to go by it.
_NOT_SHOWN = ("The key {} was retired or replaced by entries that the preparation did not show: prepare the record "
              "again.")
#: Why no recovery and no restore is made over an entry of a newer version (Phase H HR28).
_NEWER = ("this SSDS does not read the schema version of entry {}, which a newer SSDS wrote: that SSDS must judge the "
          "chain, and no recovery and no restore is made over it (§3.6; HR28)")
#: Lifecycle kinds that are not recovery entries (§22.1): they carry the expected head as ``obs`` and are admitted at
#: the held head, as a ``KEY_LIFECYCLE`` is (step 7g, reading F64).
_HEAD_KINDS = frozenset({"KEY_LIFECYCLE", "REDACTION_NOTICE"})
#: Lifecycle kinds outside Phase F's set an ``Admission`` may be built to admit, at the held head (Phase G plan GR9,
#: §3.6 6b; S-6's identity kinds since L8g, gate-lift plan R167): fixture ledgers only, through
#: ``Admission.lifecycle_kinds``. No production composition passes it, so on a real ledger they stay refused before F1
#: is reached; appending ``REPOSITORY_IDENTITY`` to ``ssdp-shadow-3`` stays A11 decision 10, the stakeholder's own.
OPT_IN_LIFECYCLE = frozenset({"MODE_TRANSITION", "LEGACY_RELEASE", "SCHEMA_MIGRATION", "RULESET_ADOPTION"}) | IDENTITY_KINDS
#: The step of Phase F that supplies each recovery kind's content check; until then it is refused.
_UNBUILT: dict[str, str] = {}


def admissible(kind: str, held: Qualification) -> bool:
    """Whether the recovery gate admits ``kind`` in ``held``'s state (reading F50)."""

    state = held.state + ("+PROVISIONAL" if held.current and held.provisional is not None else "")
    return state in RECOVERY_STATES.get(kind, frozenset())


def _incident_identity(entry: LedgerEntry) -> dict:
    return {"position": entry.position, "digest": entry.digest}


def _content_problems(kind: str, fields: Any, roots: Any, position: int, ledger_id: str) -> list[str]:
    if kind == "KEY_LIFECYCLE":
        return lifecycle_problems(fields, roots, position)
    if kind == "LINEAGE_RETIREMENT":
        return retirement_problems(fields, ledger_id)
    return [f"a {kind} is not admitted until Phase F step {_UNBUILT.get(kind, '7g')} builds its checks"]


def attestation_references(record: Mapping[str, Any], known: Any, passing: list, units: Any, objects: set) -> list[str]:
    """A continuity attestation's references (step 7f, reading F63; §23.7): its loss and every listed id exist, a
    record or a subject, and its evidence is content the ledger stores or the request carries (``REF_OBJECT``)."""

    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    ids = known | {p["id"] for p in passing}
    codes = []
    subjects = {u for u, unit in units.items() if unit.subject}  # §23.7's scope: subject ids and record ids
    if record["target"].get("loss") not in ids or any(x not in ids and x not in subjects for x in fields.get("listed") or []):
        codes.append("REF_TARGET")
    if set(fields.get("evidence") or []) - objects:
        codes.append("REF_OBJECT")
    return codes


def _judgment(record: Mapping[str, Any], after: str) -> bytes:
    """The note of one judged ``FORK_RESOLUTION``: its id, the entry it follows, and the heads with their statuses."""

    return canonical_json({"record": record["id"], "after": after, "heads": record["fields"]["abandoned"]})


def _settles(verdict: Qualification, position: int) -> bool:
    return verdict.current and verdict.head == position and verdict.provisional is None


def _would_hold(kind: str, trial: Qualification, position: int, problems: Iterable[str]) -> None:
    if not _settles(trial, position):
        raise AdmissionHalted(f"the trial qualification of this {kind} is {trial.state} at {trial.head}: "
                              f"it would not be held (reading F51)")
    if problems:
        raise AdmissionHalted(f"this {kind} could not be written to every set that must hold it (HR20): "
                              f"{'; '.join(problems)}")


def _lacking(held: Qualification) -> str:
    """What a halt adds: what the qualification says it lacks, a statement that cannot be judged among it (H7R3)."""

    return "".join(f". {why}" for why in held.missing)


def _set_in(record: Mapping[str, Any]) -> Any:
    """The witness set a recovery ``record`` names, as it is written there; None where there is none to read."""

    try:
        fields = record["fields"]
        return fields["witnesses"] if record["kind"] == "WITNESS_SET_REDESIGNATION" else fields["controls"]["witnesses"]
    except (KeyError, TypeError):
        return None


def _halted(chain: Any) -> Any:
    """``chain`` with an entry of a version that is not read taken as the halt it is where no newer SSDS wrote it (Phase H
    HR28)."""

    return chain if chain.unreadable is None else replace(
        chain, halt=chain.unreadable, unreadable=None,
        halt_reasons=(f"this SSDS does not read the schema version of entry {chain.unreadable}, and no newer one wrote it",))


def _fault(chain: Any) -> str:
    return f"is halted from entry {chain.halt} on ({'; '.join(chain.halt_reasons)}): INTEGRITY_HALT"


def _ends_before(name: str, chain: Any) -> str:
    """Why a chain with a faulty entry is not continued from its end, and from where it may be (Phase H HR28)."""

    before = chain.entries[chain.readable_through]
    return (f"{name} {_fault(chain)}, and nothing is continued from there. To continue from the last entry before it, give the "
            f"same command with --head {before.commit}")


def _faults(reading: Reading, choice: Choice | None = None) -> list[dict[str, Any]]:
    """Each chain at hand that has a faulty entry: its first one with the reasons, and its admission status where the
    record leaves it behind. A chain that is neither the replica nor the source counts where the record leaves that entry
    or a later one of it behind (Phase H HR30)."""

    named = [] if choice is None else [("the replica", choice.replica), ("the source", choice.own)]
    out, left = {}, {e.digest for e in reading.left_behind}
    for side in reading.sides:
        of = next((name for name, chain in named if chain is side.chain), "another copy")
        if side.past and (of != "another copy" or any(e.digest in left for e in side.past)):
            e, reasons = side.past[0], _halted(side.chain).halt_reasons
            out.setdefault((of, e.digest, reasons), {
                "of": of, "position": e.position, "digest": e.digest, "reasons": list(reasons),
                "status": reading.status(e.position, e.digest) if reading.off_chain(e.position, e.digest) else None})
    return list(out.values())


def _lifecycles(reading: Reading) -> list[dict[str, Any]]:
    """Each lifecycle entry that is left behind, by place, with its kind, which may be no text from a fault on (Phase H
    HR30)."""

    kinds = {(e.position, e.digest): e.lifecycle.get("kind") for e in reading.left_behind if e.lifecycle is not None}
    kinds |= {n.at: n.record["kind"] for n in reading.notices if reading.off_chain(*n.at) and n.at not in kinds
              and n.at in {(a["position"], a["digest"]) for a in reading.named}}
    return [{"position": p, "digest": d, "kind": kinds[p, d]} for p, d in sorted(kinds)]


def _repeats(record: Mapping[str, Any], part: tuple, read: Callable[[], Any]) -> bool:
    """Whether ``part`` of the record is the one in force on the chain that ``read`` gives, as that chain itself holds it
    (Phase H H7R4; SD-417): what governs the ledger, the witness set of a loss, or the key line of a human key's
    retirement. A chain that cannot be read shows nothing."""

    try:
        chain = read()
        if part == ("governs",):
            return record["governs"] == chain.genesis["governs"]
        if record["kind"] == "LEDGER_LOSS":
            return _reordered(_set_in(record), loss_in_force(chain).to_json())
        key = record["fields"]["key"]
        return trust_roots(chain.entries[: chain.readable_through + 1]).humans.get(key["id"]) == key["public_key"]
    except (AdmissionHalted, ValueError, OSError, TypeError, AttributeError, KeyError, IndexError, RecursionError):
        return False  # another's bytes may have any shape


def _said_of(remnant: Remnant) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    """The lifecycle record of an entry that a damaged folder holds, and its fields, each empty where it has none."""

    record = remnant.entry.get("lifecycle") if isinstance(remnant.entry.get("lifecycle"), Mapping) else {}
    return record, record.get("fields") if isinstance(record.get("fields"), Mapping) else {}


def _forbidding(remnant: Remnant) -> bool:
    """A retirement, an entry of a newer version, or one that revokes or replaces a key: a record that abandons it by its
    digest alone need not have seen what it says (Phase H HR31)."""

    record, fields = _said_of(remnant)
    return newer_version(remnant.entry) or record.get("kind") == "LINEAGE_RETIREMENT" \
        or record.get("kind") == "KEY_LIFECYCLE" and fields.get("action") != "REGISTER"


def _remnant(remnant: Remnant) -> str:
    """An entry that a damaged folder holds, by what it says of itself (Phase H HR31)."""

    record, fields = _said_of(remnant)
    said = f"{json.dumps(record.get('kind', remnant.entry.get('entry_kind')))} at position {json.dumps(remnant.position)}"
    if record.get("kind") == "KEY_LIFECYCLE":
        key = fields.get("key") if isinstance(fields.get("key"), Mapping) else {}
        said += f", {json.dumps(fields.get('action'))} of key {json.dumps(key.get('id'))}" + (
            f" in the place of {json.dumps(key['retires'])}" if "retires" in key else "")
    return f"{said}, {remnant.digest}"


def _names(entry: LedgerEntry) -> dict[str, Any]:
    return {"position": entry.position, "digest": entry.digest, "commit": entry.commit}


def _retiring(entry: LedgerEntry) -> bool:
    """A ``LINEAGE_RETIREMENT`` entry: the ledger's last (§24.2)."""

    return entry.lifecycle is not None and entry.lifecycle.get("kind") == "LINEAGE_RETIREMENT"


def target_type(record: Mapping[str, Any]) -> set[str]:
    """The target shape a record uses: ``delta``, ``absorption``, ``offer``, ``content_ref`` or ``paths`` for an intake
    record, matched by key subset in order (gate-lift plan R150)."""

    target = record.get("target")
    if isinstance(target, Mapping) and {"absorption", "key"} <= set(target):
        return {"delta"}
    if isinstance(target, Mapping) and "absorption" in target:  # S-2's absorption, after the delta (R150)
        return {"absorption"}
    if isinstance(target, Mapping) and "offer" in target:  # an admitted offer (R150, R153)
        return {"offer"}
    if isinstance(target, Mapping) and "paths" in target:
        return {"paths"}
    return {"content_ref"} if isinstance(target, Mapping) and "digest" in target else set()


def foreign_disposition_code(s: Any, record: Mapping[str, Any]) -> str | None:
    """S-2's step-2 refusal of a foreign change's ``INTAKE_DISPOSITION`` ``{absorption: a}`` (gate-lift plan R162;
    the round's §S-2, ``intake_gl.foreign_disposition``), or None when it passes. In order:

    1. ``REF_TARGET`` unless ``a`` is an intake object of the foreign kind: an ``ABSORPTION`` entry that moved the
       observed tree (``State.foreign_changes``; catalogue §18.4, reading GR14). C39's round adds its other form;
    2. ``BASIS_MINIMUM`` unless an ``identity`` basis entry is the target itself (SD-115; C36, SD-187);
    3. ``REF_TARGET`` for an ``{absorption}`` identity entry naming no ``ABSORPTION`` entry (Manual §8.3 step 2:
       every identity exists);
    4. for a ``QUARANTINE``, ``REF_PATHS`` unless each path is one the change changed or added (exact membership in
       its ``paths``): a path it only removed has no bytes to isolate.

    The schema-level path cases (an empty ``QUARANTINE``, paths on another outcome) meet GR24's step-1 rule first and
    read ``SCHEMA_RECORD`` (R162's mapping). Supersession across targets is step 3's ``AUTH_SUPERSEDES`` (R163)."""

    a = record["target"]["absorption"]
    change = next((c for c in s.foreign_changes if c.absorption == a), None)
    if change is None:
        return "REF_TARGET"
    identities = [e["target"] for e in record.get("basis") or [] if e.get("mode") == "identity"]
    if {"absorption": a} not in identities:
        return "BASIS_MINIMUM"
    absorptions = {s.h.chain.entries[p].digest for p in range(1, s.n + 1)
                   if s.h.chain.entries[p].entry.get("entry_kind") == "ABSORPTION"}
    if any(set(t) == {"absorption"} and t["absorption"] not in absorptions for t in identities):
        return "REF_TARGET"
    if record["outcome"] == "QUARANTINE" and not set(record["fields"]["paths"]) <= set(change.paths):
        return "REF_PATHS"
    return None


def offer_intake_code(support: Any, record: Mapping[str, Any]) -> str | None:
    offer = record["target"]["offer"]
    if admitted_offer_position(support, offer) is None or not support.s.cont(offer) or record["frame"] != "ADMITTED":
        return "REF_TARGET"
    if record.get("outcome") in {"ARCHIVE", "MARK_GENERATED", "QUARANTINE", "DISPOSABLE"}:
        return "REF_OUTCOME"
    if not any(b["mode"] == "identity" and b["target"] == {"record": offer} for b in record["basis"]):
        return "BASIS_MINIMUM"
    return None


def classification_target_exists(s: Any, record: Mapping[str, Any]) -> bool:
    """A classification's target exists and matches (Manual §8.3 step 2; Phase G plan §3.1 2c): a delta whose
    absorption began a run of the key's observed value (reading F21), current or not; or a non-empty observed path
    set, each path an entry of the observed tree at the head, a file or a directory holding one."""

    target = record["target"]
    if "delta" in target_type(record):
        return s.delta_began(target["absorption"], tuple(target["key"]))
    paths, tree = target["paths"], s.view.tree
    return bool(paths) and all(p in tree or any(t.startswith(p + "/") for t in tree) for p in paths)


def adoptable(support: Any, record: Mapping[str, Any], request: Any = ()) -> bool:
    """An adopting ``ABSORB`` names its key's current delta at the head (reading F21; revision 15), on which no
    adverse disposition stands (§18.4): standing as an adverse judgment does, by existence and without independence
    (``stands_adverse``, Manual §5.10(d); Phase G plan GR23), or carried by the same request; except one the
    ``ABSORB`` itself supersedes, whose authority Admission step 3 judges (GR25)."""

    s = support.s
    target = record["target"]
    current = s.current_delta(tuple(target["key"]))
    if current is None or current[0] != target["absorption"]:
        return False
    if any(isinstance(r, Mapping) and r is not record and r.get("kind") == "INTAKE_DISPOSITION"
           and r.get("target") == target and r.get("outcome") != "ABSORB" for r in request):
        return False
    reassessed = set(record.get("supersedes") or [])
    return not any(s.record(r)["target"] == target and s.record(r)["outcome"] != "ABSORB" and r not in reassessed
                   and support.j.stands_adverse(r) for r in s.of_kind("INTAKE_DISPOSITION"))


#: What Phase F accepts: each kind, with the target shapes whose every reference a built check verifies (step 2's
#: REF_RECORD and REF_TARGET, step 3's acceptance rules, 4c-iv's delta, 5b-iii's decision names). Every other kind
#: or shape fails closed until its checks exist: a TASK_RESULT (SD-70), a runner's evidence or its assessment (step
#: 9), an external, a human decision, an observation, a gate decision, a risk override (whose continuation names
#: subjects and items in its fields), and the rest (plan step 6c; reviews c80fc6a B1, c9c937d).
_ACCEPTED = {
    **{kind: {"units", "records"} for kind in REPORT_KINDS},
    "CHALLENGE": {"record", "triple"}, "ADJUDICATION": {"record"}, "WITHDRAWAL": {"record"},
    "NON_AUTHORSHIP_ATTESTATION": {"record"}, "MATERIALITY_RECLASSIFICATION": {"record"},
    "COORDINATION_DECISION": {"records", "units"}, "ACCEPTANCE": {"triple"}, "LEGACY_ACCEPTANCE": {"triple"},
    "REVIEW": {"triple"}, "EQUIVALENCE": {"equivalence"}, "INTAKE_DISPOSITION": {"delta"},
    "LINEAGE_ATTESTATION": {"record"},  # step 8d: a human's attestation of a co-submitted record (F72)
    "REALIZATION": {"spec"},  # step 9d-i: a runner's observation of an admitted head (F97)
    # step 9d-ii (F99-F101): an ordinary assessment, a completeness judgment, an immateriality judgment
    "EVIDENCE_ASSESSMENT": {"realization"}, "COMPLETENESS": {"completeness"}, "IMMATERIALITY": {"records"},
    "CUSTODY_ENUMERATION": {"custody"},  # step 9d-iii: an external custody runner's enumeration (F102)
    "AVAILABILITY": {"content_ref"},  # step 9g-ii: a human's or a designated runner's (SD-82; F117)
}
#: The real shadow ledger's boundary (F1, F120): exactly Phase F's accepted kinds, however Phase G grows
#: ``_ACCEPTED`` below (Phase G plan reading GR13); widening it is the stakeholder's (plan §8).
_BOUNDARY_KINDS = frozenset(_ACCEPTED)
# 7b0: recognition follows F1's frozen set; validate and gated admit an ACCEPT only on activated schema-2 /4.
_ACCEPTED["GATE_DECISION"] = {"gate"}
# Phase G step 2c: an advisory classification of an observed path set or a quarantined delta (plan §3.1 2c; SD-70)
_ACCEPTED["INTAKE_CLASSIFICATION"] = {"paths", "delta"}
# Phase G step 6d / L8j: an investigatory units proposal, or a proposal for an admitted subject's exact triple.
_ACCEPTED["RECONSTRUCTION_PROPOSAL"] = {"units", "triple"}
# Phase G step 8c-ii: an import of an external subject's acceptance and the Dispatcher's consultation of another
# ledger, each on the local EXTERNAL subject's current triple (plan §3.7 8c-ii, GR36-GR38; SD-127)
_ACCEPTED["EXTERNAL_ACCEPTANCE"] = {"triple"}
_ACCEPTED["EXTERNAL_CONSULTATION"] = {"triple"}
# Gate-lift L3b: a task's result (SD-70's gate lifted; plan §4.3). An unbound one, a human's, stays unsupported until
# L8 settles a human's content path (R23, SD-158); F1 keeps it off every real ledger (R25)
_ACCEPTED["TASK_RESULT"] = {"task"}
# Gate-lift L3c (C6, SD-154): what may be submitted with a result. A review of a transformation in its frame (R28 and
# C7 at L3d); a plan acceptance (§11.2), its supersession unsupported (SD-103); a designated runner's check execution
# (R22). Each stays off a real shadow ledger: F1's kinds are Phase F's, and a review of X names an X only an admitted
# result fixes (R25)
_ACCEPTED["REVIEW"] = {"triple", "transformation"}
# Gate-lift L9c (SD-224, SD-234, SD-235): an item-level review of the item revision's integrated result, target type 3
# with ``integrated: ITEM`` only (``supported_target``); ``JOINT_INVARIANT`` and ``HIGH_CONSEQUENCE`` stay unsupported.
# F1's kinds are Phase F's, so ``REVIEW`` passes the boundary by kind as before; on a real ledger no part integrates, so
# no item-level target is derived and step 2 refuses every ``ITEM`` review (L9c-R5)
_ACCEPTED["REVIEW"] = _ACCEPTED["REVIEW"] | {"integrated"}
_ACCEPTED["PLAN_ACCEPTANCE"] = {"units"}
_ACCEPTED["CHECK_EXECUTION"] = {"contract"}
# Gate-lift L3d (R30): a human's ACCEPT or REJECT of a memory uncertainty (§16.11 (g)(2)); any other stays unsupported
_ACCEPTED["HUMAN_DECISION"] = {"obligation"}
# Gate-lift L8f (R164): a foreign change's disposition, S-2's {absorption} target; an admitted offer's waits on L8l.
# F1's frozen kinds and its delta-only disposition case are untouched, so F1 still refuses it on a real ledger
_ACCEPTED["INTAKE_DISPOSITION"] = _ACCEPTED["INTAKE_DISPOSITION"] | {"absorption"}


def plan_acceptance_target_ok(s: Any, record: Mapping[str, Any]) -> bool:
    """C6 (SD-154), step 2: a ``PLAN_ACCEPTANCE`` names one plan subject the head holds, that plan's objective and
    its items, each at its revision at the head (§11.2), the acceptance's whole target."""

    units = (record.get("target") or {}).get("units")
    plan = s.plans.plans.get(units[0]) if isinstance(units, list) and len(units) == 1 else None
    if plan is None or plan.objective is None:
        return False
    fields = record.get("fields") or {}
    objective, items = fields.get("objective") or {}, fields.get("items") or []
    named = [i.get("unit") for i in items if isinstance(i, Mapping)]
    if objective.get("unit") != plan.objective or sorted(named) != sorted(plan.items) or len(set(named)) != len(named):
        return False
    return all(s.view.rev(e["unit"]) == e.get("rev") for e in [objective, *items])


def check_execution_ok(support: Any, record: Mapping[str, Any]) -> bool:
    """R22 / §4.7 R67: original X's current contract, C or a declared branch over the admitted interval.

    Destination eligibility is independent of currency (step 6). A first X' declaration is resolved from this
    record after step 2 has validated its rebase frame, before history contains that declaration.
    """

    from ssds.derivation import icommit_spec, params_key, runner_read

    s = support.s
    frame, target = record.get("frame"), record.get("target")
    declared = transformation_of(s, frame.get("transformation")) if isinstance(frame, Mapping) else None
    original = declared.rebases if declared is not None else frame.get("rebases") if isinstance(frame, Mapping) else None
    x = transformation_of(s, original) if original else declared
    if x is None or not isinstance(target, Mapping):
        return False
    w = Workflow(support)
    submitted = w.submitting_result(x.id)
    if submitted is None:
        return False
    eligible = target.get("candidate") == x.candidate
    if not eligible:
        for k in range(s.position_of(submitted), s.n + 1):
            spec = icommit_spec(x, s.h.head(k), s.h.trees, s.h.manifest_path, s.h.ledger_id)
            if spec is None or spec.commit != target.get("candidate"):
                continue
            if not spec.rebase and frame.get("transformation") == x.id:
                eligible = True
            if spec.rebase:
                base = declared.base if declared is not None else frame.get("base")
                candidate = declared.candidate if declared is not None else frame.get("candidate")
                adopts = declared.adopts if declared is not None else tuple(
                    (tuple(a["key"]), a["value"]) for a in frame.get("adopts", []))
                eligible = original == x.id and base == s.h.head(k) and candidate == spec.commit and adopts == x.adopts
            if eligible:
                break
    if not eligible:
        return False
    result = w.current_result(x.id)
    contract = w.conformance(result).contract[0] if result is not None else None
    ob = next((o for o in contract.obligations if o.id == target.get("obligation")), None) if contract else None
    if ob is None:
        return False
    fields = record.get("fields") if isinstance(record.get("fields"), Mapping) else {}
    named = (fields.get("template"), params_key(fields.get("params")))
    # a contract check (``content.Check``): a review or evidence verifier names no template
    checks = [c for c in (ob.verifier, *ob.secondary) if hasattr(c, "template") and hasattr(c, "params")]
    return any((c.template, params_key(c.params)) == named and runner_read(c.template) for c in checks)


def _task_of(record: Mapping[str, Any]) -> Any:
    """The task a result ends: its authenticated binding's, else its target's (``legality._task``)."""

    binding = record.get("binding") if isinstance(record.get("binding"), Mapping) else {}
    target = record.get("target") if isinstance(record.get("target"), Mapping) else {}
    return binding.get("task") or target.get("task")


def result_adoptable(support: Any, elements: list, request: Any = ()) -> bool:
    """A result's ``A`` with a candidate (gate-lift R32; S-8): one element per key, each naming its key's current
    delta at the head with that delta's value (``adopted_elements_ok``, the records-only path's own element check),
    on which no adverse disposition stands (``adoptable``: F21, GR23). Its ``A`` carries no ``ABSORB``: the adoption
    takes effect at integration (§8.3 step 4 (a), L4)."""

    if not adopted_elements_ok(support.s, elements):
        return False
    return all(adoptable(support, {"kind": "INTAKE_DISPOSITION", "outcome": "ABSORB", "supersedes": [],
                                   "target": {"absorption": e["absorption"], "key": list(e["key"])}}, request)
               for e in elements)


def _shape(target: Any) -> str | None:
    """A target's shape, by its keys, matched by subset in order: S-2's ``absorption`` after ``delta``, of which it is
    a subset, and an admitted ``offer`` (gate-lift plan R150). ``INTAKE_OFFER``'s own ``{commit, base}`` gets its entry
    at L8l, so until then it matches nothing here. An integrated result's (target type 3, gate-lift L9c): no other
    entry's key set is a subset of its keys."""

    if not isinstance(target, Mapping):
        return None
    keys = set(target)
    for shape, needed in (("triple", {"subject", "scope_id", "rev"}), ("equivalence", {"unit", "from", "to"}),
                          ("delta", {"absorption", "key"}), ("absorption", {"absorption"}), ("offer", {"offer"}),
                          ("record", {"record"}), ("records", {"records"}),
                          ("units", {"units"}), ("spec", {"spec", "claim"}),
                          ("realization", {"realization", "obligation"}),
                          ("completeness", {"scope", "classes", "membership"}), ("custody", {"runner"}),
                          ("content_ref", {"digest"}), ("paths", {"paths"}), ("task", {"task"}),
                          ("transformation", {"transformation"}), ("contract", {"obligation", "candidate"}),
                          ("obligation", {"obligation"}), ("integrated", {"integrated"}),
                          ("gate", {"gate", "subject", "core"})):
        if needed <= keys:
            return shape
    return None


@dataclass(frozen=True)
class OneRequest:
    """R121's second or third step on the principal's one-request path: its reasons, the records it refused (the
    whole request's) and refused alone (step 7's, decided records-only), what passes, the final trial and the
    integration frame when it integrates, whether it is decided records-only, and R120's pre-trial (the support the
    integration's reads take ``X`` from)."""

    reasons: set
    refused: list
    alone: list
    passing: list
    last: Any
    change: Any
    records_only: bool
    pretrial: Any


def principal_result(request: Any, records: list) -> Mapping[str, Any] | None:
    """R120: the request's own ``TASK_RESULT`` submitting its one candidate, bound to a principal's ``COORDINATE`` or
    ``CONTRACT`` task (``principal_system``), or None."""

    candidates = request.get("candidates") if isinstance(request, Mapping) else None
    if not isinstance(candidates, list) or len(candidates) != 1:
        return None
    return next((r for r in records if isinstance(r, Mapping) and r.get("kind") == "TASK_RESULT"
                 and submits(r.get("target")) and r["target"].get("candidate") == candidates[0]
                 and principal_system(r) is not None), None)


def coupling_codes(records: list) -> set[str]:
    """R119's coupling (I12, §15.5, C8): a plan change only with its ``AMEND``. Its own record-level check at step
    3's authorization, since ``outside_scope`` never fires for an ``X`` inside the plan's units; it refuses the whole
    request ``AUTH_WRITE_SCOPE``, whether or not the request carries ``candidates``:
    - a ``COORDINATE``-bound result submitting a candidate in a request carrying no ``AMEND`` of its task (another
      decision, or none);
    - a ``CONTRACT``-bound request carrying a ``COORDINATION_DECISION``."""

    records = [r for r in records if isinstance(r, Mapping)]
    amends = {_task_of(r) for r in records if r.get("kind") == "COORDINATION_DECISION" and r.get("outcome") == "AMEND"}
    for r in records:
        if r.get("kind") == "TASK_RESULT" and submits(r.get("target")) and principal_system(r) == "COORDINATE" \
                and _task_of(r) not in amends:
            return {"AUTH_WRITE_SCOPE"}
    if any(principal_system(r) == "CONTRACT" for r in records) \
            and any(r.get("kind") == "COORDINATION_DECISION" for r in records):
        return {"AUTH_WRITE_SCOPE"}
    return set()


def contract_candidate_codes(records: list, trial: Any, *, held: Any = None) -> set[str]:
    """R124's case A (SD-179; re-check M7): a ``COMPLETE`` ``CONTRACT`` result, conformance-clean and stating no memory
    uncertainty, submitting its candidate in a request without ``candidates`` is refused ``SCHEMA_UNSUPPORTED``, the
    whole request, fail closed: SD-179 chose the one-request path, and C33 (i)(b)'s two-request path was not chosen.
    A result stating an uncertainty (case C's route 1) is not refused here: it takes SD-181's reviewed path."""

    results = [r for r in records if r.get("kind") == "TASK_RESULT" and submits(r.get("target"))
               and principal_system(r) == "CONTRACT" and r.get("outcome") == "COMPLETE"]
    if not results or trial is None:
        return set()
    w = Workflow(trial)
    for r in results:
        c = w.conformance(r["id"])
        if c.clean and c.uncertainty is None and not contract_offer_stage(trial, r, held=held):
            return {"SCHEMA_UNSUPPORTED"}
    return set()


def contract_offer_stage(support: Any, result: Mapping[str, Any], head: str | None = None, *, held: Any = None) -> bool:
    """SD-203 stages clean CONTRACT only while an independently uncleared copy requires review."""

    frame = integration_frame(result["target"]["candidate"], support, head)
    if not isinstance(frame, Frame) or not frame.exists:
        return False
    offered = integration_offer_check(held if held is not None else support, frame, result)
    return bool(offered.review_required and not offered.intake_blocked)


def retained_alone(alone: list) -> list:
    """R128 (re-checks N10, N13): on the principal's one-request path, every ``COORDINATION_DECISION`` and passing
    judgment step 7 refuses alone keeps its canonical bytes, named by ``refused[].object`` (R31's ``Retained``), so
    the route predicate reads the request as submitted. Only this path: R109's frozen entries are untouched."""

    return [(rid, RETAINED if tuple(why) == ("CONFORMANCE_RESULT",) else why) for rid, why in alone]


def passing_record(record: Mapping[str, Any]) -> bool:
    return passing(dict(record))


#: The kinds whose step-2 readers index the target by the key their accepted shapes carry (gate-lift plan L8e, the
#: gate before the readers): a reconstruction proposal's ``units``, a classification's ``paths`` or ``delta``. A
#: disposition's own branch already refuses a target other than a delta first.
_READ_TARGETS = frozenset({"RECONSTRUCTION_PROPOSAL", "INTAKE_CLASSIFICATION"})


def unread_target(record: Mapping[str, Any], *, offers: bool = False) -> bool:
    """Refuse unsupported forms before their step-2 readers run, preserving the R25 salvage path."""

    kind = record.get("kind")
    if kind == "MODE_TRANSITION" and (is_subject_cutover(record.get("fields", {})) or is_unit_cutover(record.get("fields", {}))
                                      or is_rollback(record.get("fields", {}))):
        return True  # 7a-R3, 7b-iii-R10: the new lifecycle forms never enter an ordinary request trial
    if kind not in _READ_TARGETS:
        return False
    shape = _shape(record.get("target"))
    if offers and kind == "INTAKE_CLASSIFICATION" and shape == "offer":
        return False
    return shape not in _ACCEPTED[kind] or (
        kind == "RECONSTRUCTION_PROPOSAL" and shape == "triple" and record.get("frame") != "ADMITTED"
    )


def supported_target(record: Mapping[str, Any], *, offers: bool) -> bool:
    kind, shape = record.get("kind"), _shape(record.get("target"))
    if shape == "integrated" and record["target"].get("integrated") != "ITEM":
        return False  # a joint-invariant or high-consequence review stays unsupported (SD-235; L9c-R4)
    if offers and (kind == "INTAKE_OFFER" or (kind, shape) in (("INTAKE_DISPOSITION", "offer"),
                                                               ("INTAKE_CLASSIFICATION", "offer"))):
        return True
    return shape in _ACCEPTED.get(kind, ())


def item_level_target_ok(support: Any, record: Mapping[str, Any]) -> bool:
    """Step 2 for an item-level review (gate-lift L9c-R2; Manual §3.4, §8.3 step 2, §5.10 (d); SD-224): a record of
    frame ``ADMITTED`` whose target equals, as a whole object, the item revision's integrated result
    (``Workflow.item_level_target_at``) of the item it names, resolved by its ``changes`` and never by its work
    key ``of`` alone, which a same-work copy shares (Codex's review of ``fb6961cc``, B1). A passing review's is
    derived at the held head; an adverse (never-lost) review's in the state at its ``at`` entry, the admitted state it judges, as
    RRB3 admits a never-lost record about an integrated ``X``. A given ``scope``, or any other member's difference,
    makes the target unequal to every derived one, which carries none, so it is refused here, per record."""

    if support is None or record.get("frame") != "ADMITTED":
        return False  # a type-3 target names an admitted state, and a frame record's target is its frame's (§7.5)
    target = record["target"]
    at = target.get("at") if never_lost(record) else None
    return Workflow(support).item_level_target_at(target, at) == target


def gated(request: Mapping[str, Any], records: list, support: Any, change: Any, *,
          carrier: HumanCarrier | None = None, offers: bool = False) -> bool:
    """What Admission does not yet accept, though every built check passed (Phase F plan step 6c): any record
    outside ``_ACCEPTED``, and a ``TASK_RESULT`` under no task binding (a human's: gate-lift R23, until L8); a
    candidate in a request claiming no item obligation; and a records-only adoption while any admitted realization
    reads a unit of its effect-keyed write set, SD-72's wording (F42; gate-lift plan §4.7, R66): current or not,
    complete or not, its reads by the one reader step 8 uses (``reads_units``). SD-167 keeps it for records-only
    adoptions after step 8 is built.

    Built at L7e (gate-lift plan §4.9, R108; the integration design I6): the ``candidates`` term and the item-claim
    term are lifted together for a request claiming an item obligation (an item's or a part's), whose integration
    steps 1-9 now judge (``integration_codes``, ``pending_codes``, I5-I9). What stays refused, each by its owner:
    an adopting integration, until A12 (``validate`` for a request's own adoption, ``integration_frame`` for an ``X``
    whose own ``A`` is not empty, on every branch: I6, I11); more than one candidate per request (``validate``, for
    good);
    a human-produced candidate (``AUTH_WRITE_SCOPE``, until L8); a candidate with no item claim (R98's
    ``OBLIGATION_PREDICATE_UNMET``, refusal 1's ``AUTH_ENVELOPE``, refusal 3 and conformance), and here as well
    should nothing else refuse it; and an item claim with no candidate (step 7: an item obligation's predicate needs
    an integration).

    Built at L7f (gate-lift plan R125): the ``candidates`` term is lifted for a principal-bound request
    (``principal_request``): the one-request paths (R120) and case C's integrating request. It is kept, fail closed,
    for every other candidate request claiming no item obligation."""

    if any(not isinstance(r, Mapping) or not supported_target(r, offers=offers)
           or r.get("kind") == "GATE_DECISION" and (r.get("outcome") not in ("ACCEPT", "REJECT") or support is None
               or support.s.h.ruleset(support.s.n)["system"] != CUTOVER_RULESET
               or r["outcome"] == "ACCEPT" and support.s.h.schema(support.s.n) != 2)
           or r.get("kind") == "TASK_RESULT" and not isinstance(r.get("binding"), Mapping)
           and (carrier is None or r.get("id") != carrier.result)
           for r in records):
        return True  # an unbound result is a human's: unsupported until L8 (R23, SD-158)
    if request.get("candidates") and carrier is None and not principal_request(request, records, support):
        items = Workflow(support).items if support is not None else None
        claims = request.get("claims") or []
        if items is None or not any(isinstance(c, str) and items.of(c) is not None for c in claims):
            return True  # a candidate claiming no item obligation, and no principal's (R108, R125): fail closed
    adopting = isinstance(change, Frame) and change.enactment is None
    if not adopting:
        return False
    written = set(change.write_set)
    return any(reads_units(support.s, r, written) for r in support.s.of_kind("REALIZATION"))


def principal_request(request: Mapping[str, Any], records: list, support: Any) -> bool:
    """A principal-bound candidate request (R125): its own result submits the candidate, bound to a principal's task
    (R120's one-request path); or, carrying no such result and claiming nothing, its candidate's admitted
    submitting result is bound to a ``CONTRACT`` task (case C's integrating request, SD-181)."""

    if principal_result(request, records) is not None:
        return True
    candidates = request.get("candidates") or []
    if support is None or request.get("claims") or len(candidates) != 1 or not isinstance(candidates[0], str):
        return False
    found = submitted_with(candidates[0], support.s)
    result = Workflow(support).submitting_result(found[0]) if len(found) == 1 else None
    return result is not None and principal_system(support.s.record(result)) == "CONTRACT"


def submitted_with(candidate: str, s: Any) -> list[str]:
    """The transformations an admitted result submits with candidate ``C``."""

    return sorted(x for x in s.submissions if (t := transformation_of(s, x)) is not None and t.candidate == candidate)


def integration_frame(candidate: str, support: Any, head: str | None = None) -> Any:
    """``D_n[Y]``'s frame for the transformation ``X`` an admitted result submits with candidate ``C``, at the
    reconciled head ``B_n = head`` (default the head ``n`` folds to), or the code refusing it: none or more than one
    such ``X``, an enactment already integrated, a merge conflict, or an adopting ``X`` (its own ``A`` not empty:
    ``SCHEMA_UNSUPPORTED`` on every branch until A12, I6, I11). ``Y = X`` on ``icommit(X, B_n)``'s empty and
    unmoved branches, else ``X'_{B_n}`` with ``rebases = id(X)`` (the integration design I5, I6 (2); gate-lift plan
    §4.9, R96), whose ``tree(C_n)`` is the spec's merged tree (``integration_frame_at``), so it is read before any
    writer runs. Where no spec exists for another reason (a non-SHA-1 merge, a merged path map that is no Git tree)
    ``X``'s frame is returned, as built, and the trial has no ``C_n``."""

    s = support.s
    found = submitted_with(candidate, s)
    if len(found) != 1:
        return "REF_TRANSFORMATION"  # none, or more than one (a rebase frame is unsupported, Q-F6 (iii))
    x = found[0]
    if s.enactment(x) in s.integrated:
        # one enactment, one integration (SD-26; step 5d), OVERTAKEN and fenced ones included: re-application after a
        # fence is a new task and enactment (§22.3; gate-lift plan R85)
        return "OBLIGATION_REENACTED"
    t = transformation_of(s, x)
    y = integration_target(s.h, s.h.head(s.n) if head is None else head, t)
    frame = integration_frame_at(s.h, s.n, y, s.enactment(x)) if y is not None \
        else frame_at(s.h, s.n, t, s.enactment(x))
    if frame.merged is None:
        return "STRUCT_MERGE_CONFLICT"  # no frame, so nothing integrates (§7.4)
    if t.adopts:
        # an X whose own A is not empty "meets SCHEMA_UNSUPPORTED on every integration" until A12 (I6's bound, I11,
        # SD-161), on every branch of icommit(X, B_n): empty, unmoved and merge alike (L7e's check, B1). Non-merit:
        # X is not ended, since its work may integrate once A12 is accepted
        return "SCHEMA_UNSUPPORTED"
    return frame


def pending_codes(x: str, claims: Any, support: Any) -> set[str]:
    """Step 7's pending check for an integrating request (the integration design I6 (3); gate-lift plan §4.9, R98):
    ``X`` is the claimed obligation's pending candidate at the head (``Items.pending``, none of I1's ends), for every
    claim; otherwise ``OBLIGATION_PREDICATE_UNMET``, a non-merit code, since ``X`` has already ended in derivation
    and nothing waits on it (design check N14). A request claiming nothing claims no item obligation ``X`` is pending
    for (R108); it is admissible only as case C's integrating request, ``X`` the pending candidate of its ``CONTRACT``
    obligation (R125)."""

    w = Workflow(support)
    if not claims:
        # R125 (SD-181): case C's integrating request claims nothing (CONTRACT has no discharge predicate); its X is
        # the CONTRACT obligation's pending candidate (R124's reading and its latches), so a request racing an end is
        # refused here and nothing is admitted for it
        result = w.submitting_result(x)
        if result is not None and principal_system(support.s.record(result)) == "CONTRACT" \
                and w.contract_pending(x) is not None:
            return set()
        return {"OBLIGATION_PREDICATE_UNMET"}
    items = w.items
    pending = [items.of(c).pending if isinstance(c, str) and items.of(c) is not None else None
               for c in claims or []]
    if not pending or any(p is None or p.transformation != x for p in pending):
        return {"OBLIGATION_PREDICATE_UNMET"}
    return set()


def _waits(hit: Any) -> bool:
    """A conformance hit that waits on an execution or a runner, not on the candidate (§14.3, §17.5; step 5d):
    tagged where conformance makes it (review c06f5be N3), or unrealized required evidence."""

    return hit.waits or hit.template == "OBLIGATION.required_evidence"


def _stale_memory(hit: Any, conformance: Any) -> bool:
    """A stale HAS that a re-attestation restores (§16.11 (f); the design I3): ``INCOMPLETE`` because the memory
    advanced since the result's basis, not because of the result, so the candidate stays pending and ``REVALIDATE(x)``
    restores it (the design I1, "Waits, not ends"), as derivation routes an item's result (``has_restorable``;
    gate-lift plan L9b, A9-G7). A ``CONTRACT`` or investigator candidate's stale HAS ends ``X`` in derivation instead,
    where ``pending_codes`` already makes the refusal non-merit; a stale HAS beside another state-dependent
    ``INCOMPLETE`` still reads that one as the candidate's own (L9b's check N2, carried to L9d)."""

    return hit.template == "OBLIGATION.has_fresh" and conformance.has_restorable


def conformance_codes(conformance: Any) -> set[str]:
    """The exact candidate's conformance at an integration (§8.3 step 7, §14.6; step 5d). Its own defect is
    ``CONFORMANCE_FAILED``, a merit (F35): a violation; a discrepancy other than the outcome being ``COMPLETE``
    while something is still unmet, unless the result's own templates show it (F30); an ``INCOMPLETE`` that was
    evaluated (a ``DOMAIN`` template, a ``HARD`` check reporting only a signal; review b546a2b N1). What waits on an
    execution or a runner is ``CONFORMANCE_INCOMPLETE``, and the candidate stays pending; so is a stale HAS that a
    re-attestation restores (``_stale_memory``)."""

    own = any(h.cls == "VIOLATION" or (h.cls == "DISCREPANCY" and h.template != "FAITHFULNESS.outcome_consistent")
              or (h.cls == "INCOMPLETE" and not _waits(h) and not _stale_memory(h, conformance))
              for h in conformance.hits) \
        or any(h.cls in ("DISCREPANCY", "INCOMPLETE") for h in conformance.result_only)
    if own:
        return {"CONFORMANCE_FAILED"}
    return set() if conformance.clean else {"CONFORMANCE_INCOMPLETE"}


def review_codes(x: str, support: Any, workflow: Any, *, offers: Any = None) -> set[str]:
    """An integrating request claims together with its current review judgments (§11.5 (3)), read from the
    ledger (reading F32): ``REVIEW(X)`` discharged at the head (``OBLIGATION_PREDICATE_UNMET`` otherwise), by
    reviews whose judged content is what the merged state integrates (§5.10 (b); the judged-content check that
    replaces ``STALE_RETAINED``'s retained units, step 5d)."""

    s = support.s
    review = next((o for o in workflow.binding_index().values()
                   if o.kind == "REVIEW" and o.target == {"transformation": x}), None)
    # the judgments the integration claims with: passing reviews of X acting in its frame, none superseded there,
    # where a frame record's supersession acts (review b546a2b N2)
    framed = support.frame_support(x)
    there = framed.s if framed is not None else s
    reviews = [r for r in s.of_kind("REVIEW") if s.record(r)["target"] == {"transformation": x}
               and passing(s.record(r)) and r in there.records and there.acts(r) and not there.superseded(r)]
    if reviews and not any(support.j.supports_integration(r, s.n) for r in reviews):
        return {"STALE_RETAINED"}  # what was reviewed is not what integrates
    if review is None or workflow.discharge(review) not in ("DISCHARGED", "DISCHARGED_PROVISIONAL"):
        return {"OBLIGATION_PREDICATE_UNMET"}  # no current, qualified, independent passing review yet
    if s.h.ruleset(s.n)["system"] == CUTOVER_RULESET:
        qualifying = workflow.integration_reviews(review)
        if not qualifying:
            return {"OBLIGATION_PREDICATE_UNMET"}
        if offers is not None and (offers.review_required or offers.shared.own_authors) and not any(
            offer_review_accepts(support, offers, rid) for rid in qualifying
        ):
            return {"REF_REVIEW"}
        return set()
    if offers is not None and (offers.review_required or offers.shared.own_authors) and not any(
        support.j.supports_integration(rid, s.n) and not framed.j.nonind(rid)
        and framed.current(rid) > 0 and offer_review_accepts(support, offers, rid)
        for rid in reviews if framed is not None
    ):
        return {"REF_REVIEW"}
    return set()


def refused_native_effect(head: Any, frame: Any) -> bool:
    """Whether ``History._fold`` would refuse ``frame``'s native carrier effect on the held prefix ``head``: the
    predicates its /4 fold owners read before folding an integration (``cutover``'s, ``unit_cutover``'s and
    ``rollback``'s ``integration_effect``; Manual §19.5, 7b-i-R9, 7b-ii-R9, 7b-iii-R8), on the same prefix and exact
    final ``Y``. A whole-subject cutover with a missing condition, a native unit entry with any code, or a native exit
    its approvals do not carry. The request trial never folds such a frame (7b-i-R8, 7b-ii-R8, 7b-iii-R7)."""

    return (any(q.missing for q in cutover_conditions(head, frame))
            or bool(unit_cutover_codes(head, frame))
            or bool(rollback_exits(frame)) and bool(unit_rollback_codes(head, frame)))


def integration_codes(candidate: str, support: Any, binding: Any, head: str | None = None,
                      one_request: bool = False, *, integration_merits: set[str] | None = None,
                      held: Any = None) -> set[str]:
    """Steps 3-4 of an integrating request for ``C`` (Phase F 4c-iii), on the frame of the transformation an
    admitted result submits with that candidate, bound to that result's producing task (else fail closed): its
    write set within the bound contract's write scope and clear of plan units and unnamed verification rules
    (``AUTH_WRITE_SCOPE``); no protected surface touched when an agent made the candidate (``AUTH_PROTECTED``); §8.3 step 4's structure on the merged tree; and
    §7.6's enactment condition for every promotion or restoration (``ENACTMENT_MISSING``); and step 5's static
    support graph read in the frame, where changed structure re-routes it (``CYCLE_SUPPORT``, reading F24). All on
    ``Y`` in ``D_n[Y]`` at the reconciled head ``head`` (``integration_frame``; R96); the write scope is the contract
    ``X``'s current result is bound to, resolved as I3 resolves it (R105, R40).

    For a principal-bound integration (gate-lift plan R118; the integration design I12) the write scope is §13.6's,
    the plan's units, with R118's manifest reading, and L3's refusal 3 (plan units) is replaced by it: its ``PLAN``
    term is skipped, its ``EVIDENCE_SPEC`` term kept. A principal plan change leaving its plan without a resolving
    Objective, or no longer a plan, is refused ``SCHEMA_UNSUPPORTED`` (C34's interim refusal, R122). On the
    one-request path (``one_request``) no ``REVIEW(X)`` precedes the integration (R120)."""

    s = support.s
    frame = integration_frame(candidate, support, head)
    if isinstance(frame, str):
        return {frame}
    if staged_cutover_integrations(frame):
        return {"SCHEMA_UNSUPPORTED"}  # resume scope retains 7a-R8 for these forms
    y = frame.x
    x = y.rebases or y.id
    workflow = Workflow(support)
    result = s.record(workflow.submitting_result(x))
    envelope = binding.get("envelope") if isinstance(binding, Mapping) else None
    human = binding.get("human") if isinstance(binding, Mapping) else None
    producing = (isinstance(envelope, Mapping) and envelope.get("task_id") == s.enactment(x)) or (
        isinstance(human, Mapping) and human.get("actor") == result["actor"])
    if not producing:
        return {"AUTH_ENVELOPE"}  # §11.5 (3): an integration request is bound to the producing task (step 5d)
    codes = {f.code for f in frame.structural.findings}
    conformance = workflow.conformance(workflow.current_result(x))  # R46
    codes |= conformance_codes(conformance)
    offer_check = integration_offer_check(held if held is not None else support, frame, result, atomic=one_request)
    if offer_check.intake_blocked:
        codes.add("REF_INTAKE")
        if integration_merits is not None and offer_check.intake_adverse and not (
            offer_check.missing_offers or offer_check.unreadable
        ):
            integration_merits.add("REF_INTAKE")
    # A named offer's moved context loses its judgments on the ordinary lost-review route, never here (SD-207).
    elif one_request and offer_check.atomic_wait:
        codes.add("REF_REVIEW")
    elif not one_request:
        judged = review_codes(x, support, workflow, offers=offer_check)
        if integration_merits is not None:
            integration_merits.update(judged & {"REF_REVIEW"})  # X's reviews lack an offer's path: a merit (L8l, C36)
        codes |= judged
    contract = conformance.contract[0]
    plan = conformance.principal_plan  # a principal's: the plan whose units it writes (R118)
    if contract is None or outside_scope(frame, contract.write_scope, plan):
        codes.add("AUTH_WRITE_SCOPE")
    else:
        kinds = {u: frame.structure.kind(u) if u in frame.structure.units else frame.head_view.structure.kind(u)
                 for u in frame.write_set}
        authorized = cutover_authorized(frame)  # SD-260: a plan's own cutover mode is its record's, not a plan write
        if plan is None and any(k == "PLAN" and u not in authorized for u, k in kinds.items()) or any(
                k == "EVIDENCE_SPEC" and u not in contract.evidence_specs for u, k in kinds.items()):
            codes.add("AUTH_WRITE_SCOPE")  # plan units (but a principal's) and unnamed verification rules (§12.3)
    agent_made = result["actor_class"] == "AGENT" or any(
        str(a).startswith("agent:") for a in (result.get("binding") or {}).get("lineage") or [])
    if agent_made and protected_touched(frame, s.policy, s.h.policy_path):
        codes.add("AUTH_PROTECTED")  # agents cannot modify a protected surface, however it is integrated (§25.3)
    if s.h.ruleset(s.n)["system"] in MODE_INHERITANCE_SYSTEMS:
        # Cutover proofs have their own non-merit token; other tenure starts retain theirs.
        missing_enactment = any(proof.waiting_for for proof in enactment_preflight(support, frame)
                                if proof.subject not in frame.cutovers and proof.subject not in unit_cutover_destinations(frame))
    else:
        missing_enactment = any(not support.prospectively_accepted(x, uid) for uid in frame.structural.tenure_starts)
    move_code = move_approval_code(support, frame)
    if move_code is not None:
        codes.add(move_code)
        if move_code == "REF_TARGET" and integration_merits is not None:
            integration_merits.add(move_code)
    if missing_enactment:
        codes.add("ENACTMENT_MISSING")
    if frame.exists:
        premise_head = held if held is not None else support
        # An atomic request cannot contribute its own conditions 1-4. Rebuild Y
        # on that held prefix rather than exposing the request trial to the query.
        premise_frame = integration_frame(candidate, premise_head, head) if held is not None else frame
        if held is not None and not isinstance(premise_frame, Frame):
            # No producing result in H means no admissible own unit decision.
            # Inspect the already computed Y: its virtual rebase commit need
            # not have been materialized, and no held frame can establish it.
            if unit_cutover_destinations(frame):
                codes.add("ENACTMENT_MISSING")
            if rollback_exits(frame):
                codes.add("STRUCT_MODE_MIXED")  # no held record can approve the exit (GL's no-record mapping)
        elif isinstance(premise_frame, Frame):
            if any(q.missing for q in cutover_conditions(premise_head, premise_frame)):
                codes.add("ENACTMENT_CUTOVER")
            native_codes = unit_cutover_codes(premise_head, premise_frame)
            codes |= native_codes
            if "REF_TARGET" in native_codes and integration_merits is not None:
                integration_merits.add("REF_TARGET")
            exit_codes = unit_rollback_codes(premise_head, premise_frame)  # 7b-iii-R5/R7, before any trial
            codes |= exit_codes
            if integration_merits is not None:
                # REF_TARGET, and a native exit with no record at all (STRUCT_MODE_MIXED, GL's no-record mapping;
                # 7b-iii detailing R7, B9-G11: merit, X ends), are terminal refusals of the carrier: no integration
                # remains on which to decide a discharge claim (F-RP79B). An ineligible record stays
                # ENACTMENT_MISSING, a non-merit wait.
                integration_merits.update(exit_codes & {"REF_TARGET", "STRUCT_MODE_MIXED"})
    framed = frame_state(s.h, s.n, y.id, s, transformation=y)  # D_n[Y] (R96)
    if plan is not None and framed is not None:
        after = framed.plans.plans.get(plan)
        if after is None or after.objective is None:
            # C34's interim refusal (R122; same-family re-check B7): no PLAN_ACCEPT or coverage could restore a plan
            # left without its Objective, or no longer a plan; a narrow departure from §11.3, fail closed until C34
            codes.add("SCHEMA_UNSUPPORTED")
    if framed is not None and Support(framed).grows_a_cycle(support):
        codes.add("CYCLE_SUPPORT")  # step 5 read in the frame, where its changes re-route validity (F24)
    if framed is not None:
        codes |= step8_codes(support, Support(framed), x, set(frame.write_set))
    return codes


def step8_codes(head: Any, framed: Any, x: str, written: set[str]) -> set[str]:
    """Step 8, no collateral regression (catalogue §8.3 step 8, R15; the integration design I7; SD-167, SD-172;
    gate-lift plan §4.7, R65), on the frame and current result step 7 read: ``REGRESSION`` (merit) for a demonstrated
    fall of an affected ``ev`` or ``qual``, else ``OBLIGATION_EVIDENCE_UNRERUN`` (non-merit) while a fall waits only
    for reruns the frame derives. Derivation's ``regression.collateral`` owns the facts."""

    from ssds.derivation import collateral

    falls = collateral(head, framed, x, written)
    if any(f.verdict == "REGRESSION" for f in falls):
        return {"REGRESSION"}
    return {"OBLIGATION_EVIDENCE_UNRERUN"} if falls else set()

__all__ = ["Admission", "AdmissionHalted", "BoundaryRefused", "Decision", "EntryInvalid", "LEAF_FIELDS",
           "RESERVED_LEAVES", "RetirementRefused", "UNREALIZED_STEPS", "integration_codes", "integration_frame",
           "pending_codes", "shadow_boundary", "step8_codes"]
