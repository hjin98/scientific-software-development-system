"""The Dispatcher's requests: integration requests and the re-request of an overtaken basis (catalogue §9.1, §11.5;
Phase F step 8g-i, reading F73).

An integrating request is §11.5 (3)'s: "the candidate plus references to those admitted records", carrying no new
judgment. The task's ``TASK_RESULT`` is its own records-only request, admitted first (§11.5 (1)); the integrating
request carries no record, and Admission reads the transformation that admitted result submits, with its judgments,
from the ledger (F32), signed by the producing task's credential. It claims the producing task's item obligation
(R99), and Admission judges it on ``Y`` in ``D_n[Y]`` and integrates it (gate-lift plan §4.9: built at L7d, its
``gated`` terms lifted at L7e, R108). ``integration_due`` says when the Dispatcher would submit it (I6). The
Dispatcher's pass (``serve.ServePass``, L9e-R1) submits it, composed only by an explicit scratch composition with a
real ``Publisher`` (R109); the CLI's ``dispatcher serve`` stays observe-only under F1 and composes no pass.

A request whose basis is overtaken is revalidated, never silently admitted (§9.1). Admission revalidates first: its
step 9 absorbs the observed head and revalidates the same request there. The Dispatcher acts only on that outcome:
while it is pending the task stays open, so no second task is issued for its obligation (``issuable``). Once it is
known, the old task is finished and derivation's own route at the new head governs: a new task is issued only where
the obligation is ``READY`` again, and the old basis is never resubmitted (reading F73; plan check of 53216046).

A ``REISSUE(envelope)`` obligation is the Dispatcher's mechanical duty (R0; step 8g-ii, reading F74): the original
task is re-issued by a key in force, its envelope copying the original's task, obligation, role, contract revision and
``governs``, and each retained record is resubmitted unchanged but for its binding and a provenance citing the
refusal, keeping its original actor and lineage. The re-issue's route is ``MANUAL``: the resubmission launches no
session, so no launch is attested for one; authentication checks the records' lineage against the retained record.
"""

from __future__ import annotations

import dataclasses
import json
from typing import Any

from ssds.admission.request import binding_digest, resubmitted
from ssds.ledger.read import CUTOVER_RULESET
from ssds.derivation import unit_cutover_codes, staged_cutover_integrations, cutover_conditions, OfferIntegrationCheck, integration_offer_check, move_approval_code
from ssds.derivation import unit_rollback_codes  # 7b-iii-R7: native unit exits wait non-merit
from ssds.derivation import (Enactment, F, Support, Workflow, collateral, derive, enactment_preflight, frame_state, integration_frame_at,
                             integration_target, integration_trial, passing, transformation_of)

from .schedule import NotIssuable, Task, ready


def integration_request(issued: Any, candidate: str, base_position: int, base_commit: str) -> dict[str, Any]:
    """The integrating request for ``candidate``, which the producing task ``issued``'s admitted result submits
    (§11.5 (3): "claiming its obligation"): no record, the references read from the ledger, and ``claims: [o]``, the
    producing task's bound item obligation (a part's own obligation for a partition's task), its envelope's
    ``obligation_id`` (the integration design I6; gate-lift plan §4.9, R99). A ``CONTRACT`` task's (case C's
    reviewed path, SD-181) claims nothing: ``claims: []`` (R125). ``base_commit`` is the head the Dispatcher read."""

    revision = issued.envelope.get("contract_revision")
    # R125 (SD-181): a CONTRACT-bound producer's request claims nothing, since CONTRACT has no discharge predicate
    contract = isinstance(revision, dict) and revision.get("system") == "CONTRACT"
    request: dict[str, Any] = {"binding": None, "claims": [] if contract else [issued.envelope["obligation_id"]],
                               "base_position": base_position, "base_commit": base_commit,
                               "candidates": [candidate], "adopted_deltas": [], "records": [], "objects": {}}
    request["binding"] = issued.binding(request)
    return request


#: The discharge states (§10.4), as Admission's step 7 reads them (``legality._DISCHARGED``)
_DISCHARGED = frozenset({"DISCHARGED", "DISCHARGED_PROVISIONAL"})
#: I6's conditions for submitting an integrating request, in the order ``integration_due`` reports them
DUE_CONDITIONS = ("pending", "adoption", "frame", "conformance", "review", "intake", "enactment", "status", "gates", "evidence", "predicate",
                  "step 8")


@dataclasses.dataclass(frozen=True)
class IntegrationDue:
    """``integration_due``'s answer: the claimed obligation ``o`` (``None`` where ``X`` is pending for none), the head
    it was read at, ``id(Y)`` there, and the conditions that do not hold (``DUE_CONDITIONS``). Due when none."""

    obligation: str | None
    head: str
    integrates: str | None
    unmet: tuple[str, ...]
    enactments: tuple[Enactment, ...] = ()
    offer_check: OfferIntegrationCheck | None = None

    @property
    def due(self) -> bool:
        return not self.unmet

    def __bool__(self) -> bool:
        return self.due


def integration_due(workflow: Workflow, x: str) -> IntegrationDue:
    """Whether the Dispatcher submits ``X``'s integrating request now (the integration design I6, "when the Dispatcher
    submits"; catalogue §11.5 (3); gate-lift plan §4.9, R99): "once the discharge predicate would hold on the
    integration Admission would perform at the head it read". A pure function of derived state at ``workflow``'s
    head ``B_n``, never of Admission's internals (§26.1). Each condition is reported by name:

    - **pending**: ``X`` is some item or part obligation's pending candidate (``Items.pending``, R98), the one it
      claims (the other conditions are still reported without it, but for the predicate's terms, which need ``o``);
      or a ``CONTRACT`` obligation's (R124's reading, case C; R125), which has no discharge predicate, so no
      predicate terms are read and ``o`` is that obligation, for reporting (its request claims nothing);
    - **adoption**: ``X``'s own ``A`` is empty: an adopting integration meets ``SCHEMA_UNSUPPORTED`` on every
      branch until A12, so the Dispatcher never submits one (I6's bound, I11; L7e's check, B1);
    - **frame**: ``Y`` exists at ``B_n`` (``icommit(X, B_n)`` has a spec, and ``D_n[Y]`` a frame, §7.4);
    - **conformance**: clean conformance of ``X``'s current result (R46), at the head and after the integration;
    - **review**: the current review judgments: ``REVIEW(X)`` discharged at the head by reviews whose judged content
      is what integrates (§5.10 (b)), and the predicate's review term after the integration;
    - **intake**: named offers await independent clearance, or offer references cannot be read. A standing adverse
      disposition and a newly required review item are decided by Admission's merit check;
    - **enactment**: an activated tenure start has its prospective judgment and required source proof on final Y,
      and a mode move has its approval. An invalidated or ambiguous approved crossing goes to Admission for a
      target refusal and a new iteration;
    - **status**, **gates**, **evidence**: the predicate's subject terms after the integration (§10.4) that fail
      (``F``): unblocked, every required gate, and the claimed obligation's evidence (``ev``, ``qual``) holding with
      any reruns, read in the trial of the integration (``derivation.integration_trial``), whose ``Y`` is Admission's
      own (R96, R107);
    - **predicate**: the predicate is ``P`` with no ``F`` term, and no provisional permission applies (§10.3, §10.5:
      ``P`` discharges only "inside an in-force override's scope or where policy permits it for the kind"), or a
      partitioned item's composite predicate fails, after the integration;
    - **step 8**: no affected term falls between the head and ``D_n[Y]`` (catalogue §8.3 step 8; I7).

    The request is issued by the Dispatcher's pass (``serve.ServePass``, L9e-R1), on scratch compositions only: under
    F1 the CLI's ``dispatcher serve`` is observe-only. A tree that cannot be read raises, as derivation does."""

    s = workflow.s
    head = s.h.head(s.n)
    unmet: set[str] = set()
    claimed = next((i for i in [*workflow.items.all, *(p for i in workflow.items.all for p in i.parts)]
                    if i.pending is not None and i.pending.transformation == x), None)
    contract = workflow.contract_pending(x) if claimed is None else None  # R125: case C's CONTRACT candidate
    o = claimed.obligation.id if claimed is not None else contract.obligation.id if contract is not None else None
    if claimed is None and contract is None:
        unmet.add("pending")
    t = transformation_of(s, x)
    if t is not None and t.adopts:
        unmet.add("adoption")
    y = integration_target(s.h, head, t) if t is not None else None
    frame = integration_frame_at(s.h, s.n, y, s.enactment(x)) if y is not None else None
    if frame is None or not frame.exists:
        unmet.add("frame")
        return IntegrationDue(o, head, y.id if y is not None else None, tuple(c for c in DUE_CONDITIONS if c in unmet))
    result = workflow.current_result(x)
    if result is None or not workflow.conformance(result).clean:
        unmet.add("conformance")
    review = next((r for r in workflow.binding_index().values()
                   if r.kind == "REVIEW" and r.target == {"transformation": x}), None)
    if review is None or workflow.discharge(review) not in _DISCHARGED:
        unmet.add("review")
    elif s.h.ruleset(s.n)["system"] == CUTOVER_RULESET:
        if not workflow.integration_reviews(review):
            unmet.add("review")
    else:
        passing_reviews = [r for r in s.of_kind("REVIEW") if s.record(r)["target"] == {"transformation": x}
                           and passing(s.record(r))]
        if passing_reviews and not any(workflow.d.j.supports_integration(r, s.n) for r in passing_reviews):
            unmet.add("review")
    submitting = workflow.submitting_result(x)
    offer_check = integration_offer_check(workflow.d, frame, s.record(submitting), obligation=o) \
        if submitting is not None else None
    if offer_check is not None and offer_check.dispatcher_wait:
        unmet.add("intake")
    native_codes = unit_cutover_codes(workflow.d, frame)
    cutover_missing = any(q.missing for q in cutover_conditions(workflow.d, frame))
    enactments = enactment_preflight(workflow.d, frame)
    move_code = move_approval_code(workflow.d, frame)
    exit_codes = unit_rollback_codes(workflow.d, frame)  # 7b-iii-R7
    if staged_cutover_integrations(frame) or cutover_missing or any(proof.waiting_for for proof in enactments) or move_code == "ENACTMENT_MISSING" or native_codes & {"ENACTMENT_MISSING", "ENACTMENT_CUTOVER", "ENACTMENT_RELEASE"} \
            or exit_codes & {"ENACTMENT_MISSING", "ENACTMENT_ROLLBACK"}:
        unmet.add("enactment")
    if claimed is not None and "enactment" not in unmet and move_code != "REF_TARGET" and "REF_TARGET" not in native_codes \
            and not exit_codes & {"REF_TARGET", "STRUCT_MODE_MIXED"}:
        # Only evaluate a claimed predicate on an enactable Y. CONTRACT has no discharge predicate (R125).
        after = Workflow(integration_trial(workflow.d, frame, head))
        item = after.items.of(o)
        if item is None:
            unmet.add("pending")
        elif item.discharge() not in _DISCHARGED:
            terms = item.predicate_terms if not (item.share is None and item.partition is not None) else {}
            named = {"integration": "frame", "conformance": "conformance", "objections": "review",
                     "review": "review", "status": "status", "gates": "gates", "evidence": "evidence"}
            unmet |= {named[k] for k, v in terms.items() if v == F} or {"predicate"}
    framed = frame_state(s.h, s.n, y.id, s, transformation=y)
    if framed is None or collateral(workflow.d, Support(framed), x, set(frame.write_set), workflow):
        unmet.add("step 8")
    return IntegrationDue(o, head, y.id, tuple(c for c in DUE_CONDITIONS if c in unmet), enactments, offer_check)


def rerequest(journal: Any, task: Task, decision: Any, chain: Any, trees: Any, held: Any,
              ancestry: Any = None, parents: Any = None) -> Task | None:
    """§9.1, on Admission's outcome ``decision`` for ``task``'s request: finish ``task``; if derivation at ``held``'s
    head finds its obligation ``READY`` again, the new task to issue there (the caller issues it through ``issue``),
    else None. ``ancestry`` is the composition's commit-graph reader (R15), ``parents`` its product-repository parent
    reader (gate-lift plan §4.9, R113: R97's readback filter; absent, the full fallback)."""

    if decision is None:
        raise ValueError("the Dispatcher acts only on Admission's outcome (reading F73)")
    journal.finished(task.task_id)
    return next((t for t in ready(chain, trees, held, ancestry, parents) if t.obligation_id == task.obligation_id),
                None)


def reissues(chain: Any, trees: Any, held: Any, ancestry: Any = None,
             parents: Any = None) -> list[tuple[dict[str, Any], dict[str, dict[str, Any]]]]:
    """Each ``REISSUE`` obligation derived at ``held``'s head: the original envelope, read from the binding object
    stored with the refusal, and the retained records it lists (refused identity -> retained body)."""

    if not held.current or held.provisional is not None or held.head is None:
        raise NotIssuable(f"the ledger is {held.state} at {held.head}: nothing is re-issued (§23.4)")
    prefix = dataclasses.replace(chain, entries=chain.entries[: held.head + 1])
    objects = {d: o for e in prefix.entries for d, o in e.objects.items()}
    out = []
    for o in Workflow(derive(prefix, trees, ancestry=ancestry, parents=parents)).obligations:
        if o.kind == "REISSUE":
            original = json.loads(objects[o.target["envelope"]])["envelope"]
            out.append((original, {rid: json.loads(objects[rid]) for rid in o.params["records"]}))
    return out


def reissue(issuer: Any, original: dict[str, Any], held: Any) -> Any:
    """The original task re-issued by ``issuer``'s key, in force, at the named head ``held`` (reading F74)."""

    if not held.current or held.provisional is not None or held.head is None:
        raise NotIssuable(f"the ledger is {held.state} at {held.head}: nothing is re-issued (§23.4)")
    return issuer.issue(task_id=original["task_id"], obligation_id=original["obligation_id"], role=original["role"],
                        contract_revision=original["contract_revision"], governs=original["governs"], route="MANUAL",
                        issued_at_position=held.head, predecessors=original.get("predecessors"))


def resubmission(issued: Any, retained: dict[str, dict[str, Any]], base_position: int, base_commit: str) -> dict[str, Any]:
    """The request resubmitting ``retained`` (refused identity -> retained body, as a ``REISSUE`` obligation lists
    them) under the re-issued task ``issued``."""

    digest = binding_digest(issued.binding())
    request: dict[str, Any] = {"binding": None, "claims": [], "base_position": base_position, "base_commit": base_commit,
                               "candidates": [], "adopted_deltas": [], "objects": {},
                               "records": [resubmitted(body, rid, digest) for rid, body in sorted(retained.items())]}
    request["binding"] = issued.binding(request)
    return request


__all__ = ["DUE_CONDITIONS", "IntegrationDue", "integration_due", "integration_request", "reissue", "reissues",
           "rerequest", "resubmission"]
