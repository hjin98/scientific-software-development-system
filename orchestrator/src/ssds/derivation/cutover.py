"""Fixture subject cutover facts and their pre-entry window (Manual §19.5; 7a-R2 to R4).

Discovery is independent of frame existence, support currency and workflow discharge.
The lifecycle attests a prospective transition; the integrating admission enacts it.
"""

from dataclasses import dataclass
from collections.abc import Mapping
from typing import Any

from ssds.content import Item
from ssds.ledger.read import CUTOVER_RULESET, is_subject_cutover, rollback_form_refusal
from .frames import frame_at, transformation_of
from .plans import resolve, tightens, units_in
from .state import F, State


@dataclass(frozen=True)
class Carrier:
    transformation: Any
    enactment: str
    result: Any


def carrier(state: State, declaration: Any) -> Carrier | None:
    """Resolve a declared original/rebase frame to its immutable first producing result."""

    if not isinstance(declaration, dict) or "transformation" not in declaration:
        return None
    x = transformation_of(state, declaration["transformation"])
    if set(declaration) != {"transformation"} and (x is None or set(declaration) != {
        "transformation", "base", "candidate", "adopts", "rebases"
    } or (x.base, x.candidate, x.rebases, x.adopts) != (
        declaration["base"], declaration["candidate"], declaration["rebases"],
        tuple((tuple(a["key"]), a["value"]) for a in declaration["adopts"])
    )):
        return None
    task = state.enactment(x.id) if x is not None else None
    if task is None:
        return None
    original = x.rebases or x.id
    for rid in state.of_kind("TASK_RESULT"):
        fact = state.records[rid]
        target = fact.record["target"]
        if target.get("transformation") == original and target.get("task") == task:
            return Carrier(x, task, fact)
    return None


def records(state: State, enactment: str, subject: str | None = None) -> tuple[Any, ...]:
    """Admitted subject cutovers of an enactment, without any prospective-support premise."""

    if state.h.ruleset(state.n)["system"] != CUTOVER_RULESET:
        return ()
    found = []
    for rid in state.of_kind("MODE_TRANSITION"):
        fact = state.records[rid]
        r = fact.record
        if fact.entry_kind != "LIFECYCLE" or not is_subject_cutover(r["fields"]):
            continue
        c = carrier(state, r["frame"])
        if c is not None and c.enactment == enactment and (subject is None or r["fields"]["subject"] == subject):
            found.append(fact)
    return tuple(found)


def form_problems(fields: Mapping[str, Any]) -> list[str]:
    """SD-228/S-25's settled ordering after shape validation; a NATIVE source is 7b-iii-R1's shared rollback
    classifier's (RN9: a quiescence-only native exit is a missing-baseline rollback, ENACTMENT_ROLLBACK)."""

    refusal = rollback_form_refusal(fields)
    if refusal is not None:
        return [refusal]
    source, target = fields["from"], fields["to"]
    if source == target:
        return ["SCHEMA_RECORD: from and to must differ"]
    if "UNCLASSIFIED" in (source["mode"], target["mode"]):
        return ["REF_MODE: UNCLASSIFIED is classified through intake"]
    if source["mode"] not in ("LEGACY", "UNGOVERNED") or target["mode"] != "NATIVE":
        return ["SCHEMA_RECORD: only a non-native subject cutover has this form"]
    return []


def _accepted_item(state: State, c: Carrier) -> Item | None:
    """The result's bound immutable item and the plan acceptance that covered it before submission."""

    from .support import Support

    named = (c.result.record.get("binding") or {}).get("item")
    if not isinstance(named, dict) or set(named) != {"unit", "rev"}:
        return None
    prior = State(state.h, c.result.position - 1)
    found = prior.plans.item_at(named["unit"], named["rev"])
    if found is None or not isinstance(found[1].parsed, Item):
        return None
    view, part = found
    support = Support(prior)
    for rid in prior.of_kind("PLAN_ACCEPTANCE"):
        acceptance = prior.record(rid)
        if acceptance["outcome"] != "ACCEPTED" or support.current(rid) == F:
            continue
        for bound in acceptance["fields"]["items"]:
            if bound["unit"] != named["unit"]:
                continue
            old = prior.plans.item_at(bound["unit"], bound["rev"])
            if old is not None and isinstance(old[1].parsed, Item) and (
                bound["rev"] == named["rev"] or tightens(old[1].parsed, prior.plans.prose(old[1], old[0]),
                                                        part.parsed, prior.plans.prose(part, view), view)
            ):
                return part.parsed
    return None


def transition_problems(support: Any, record: Any) -> list[str]:
    """R3's non-appending refusals, shared by lifecycle Admission and pre-entry replay."""

    state = support.s
    system = state.h.ruleset(state.n)["system"]
    if system != CUTOVER_RULESET:
        return ["SCHEMA_UNSUPPORTED: subject cutover requires the /4 fixture system"]
    fields = record["fields"]
    problems = form_problems(fields)
    if problems:
        return problems
    subject = fields["subject"]
    structure = state.view.structure
    if subject not in structure.units or structure.subj(subject) != subject or structure.kind(subject) in (
        "UNCLASSIFIED", "MANIFEST", "POLICY", "EXTERNAL"
    ) or subject.startswith("ssds."):
        return ["REF_TARGET: a cutover names an effective non-reserved subject"]
    c = carrier(state, record["frame"])
    if c is None:
        return ["ENACTMENT_FRAME: a cutover needs an admitted producing result in a transformation frame"]
    if c.enactment in state.integrated:
        return ["ENACTMENT_FRAME: the carrier enactment already integrated"]
    if records(state, c.enactment, subject):
        return ["ENACTMENT_FRAME: a cutover of this subject is already admitted in this enactment"]
    frame = frame_at(state.h, state.n, c.transformation, c.enactment)
    new = frame.structure
    if subject not in new.units or new.subj(subject) != subject or \
            (structure.kind(subject), structure.domain(subject)) != (new.kind(subject), new.domain(subject)):
        return ["ENACTMENT_FRAME: the carrier must preserve the subject's kind and domain"]
    item = _accepted_item(state, c)
    kind = structure.kind(subject)
    if item is None or (item.kind, item.authority) != ("AUTHOR", kind) and kind in ("D1", "D2", "D3") \
            or item is not None and kind not in ("D1", "D2", "D3") and item.kind != "MIGRATE":
        return ["ENACTMENT_FRAME: the carrier needs its bound accepted item of the subject's authoring/migration kind"]
    atoms, unresolved = resolve(state.view, item.affected)
    if unresolved or subject not in units_in(state.view, atoms):
        return ["ENACTMENT_FRAME: the bound accepted item's affected does not name the subject"]
    if not frame.exists:
        return ["ENACTMENT_FRAME: the carrier has no well-formed transformation frame"]
    if record["actor"] not in state.policy.get(structure.domain(subject), "cutover_holders", ()):
        return ["AUTH_ACTOR: the human is not a designated domain cutover holder"]
    if dict(fields["from"]) != dict(state.h.mode(state.n, subject)):
        return ["REF_TARGET: the signed source differs from the entire admitted mode"]
    if fields["to"] != {"mode": "NATIVE", "ruleset": system}:
        return ["AUTH_VERSION: the native target must pin the held fixture system"]
    return []


@dataclass(frozen=True)
class CutoverConditions:
    """Held-prefix premises for one admitted decision, numbered as Manual §19.5.

    A structural refusal remains structural, even though an absent frame cannot
    supply the acting-record premises (5/6).
    """

    subject: str
    record: str
    reconstruction: Any
    minimum: str | None
    endpoints: tuple[str | None, str | None]
    equivalences: tuple[str, ...]
    acceptance: str | None
    promotion: tuple[int, str | None] | None
    release_required: bool
    releases: tuple[str, ...]
    conditions: tuple[bool, bool, bool, bool, bool, bool]
    #: SD-273 (C77 B): a PLAN subject whose policy has no ``[domains.plan] acceptors`` list, so no one is designated
    undesignated: bool = False

    @property
    def diagnostics(self) -> tuple[str, ...]:
        """SD-256 fail-closed reason; no default is invented. SD-273: an absent plan acceptors list waits condition 3."""

        out = []
        if self.minimum is None:
            out.append(f"ENACTMENT_CUTOVER: {self.subject}: condition 1 has no reconstruction minimum")
        if self.undesignated and not self.conditions[2]:
            out.append(f"ENACTMENT_CUTOVER: {self.subject}: condition 3 has no designated plan acceptor "
                       "([domains.plan] acceptors is absent)")
        return tuple(out)

    @property
    def missing(self) -> tuple[int, ...]:
        return tuple(i for i, holds in enumerate(self.conditions, 1) if not holds)


def _promotion(state: State, subject: str) -> tuple[int, str | None] | None:
    """Last admitted part-to-subject/restoration boundary; scope/mode changes do not erase it.

    None means a whole subject at genesis. An unresolved retained episode has a
    position but no source, and fails closed rather than acquiring that exemption.
    """

    for position in range(state.n, 0, -1):
        after, before = state.h.view(position).structure, state.h.view(position - 1).structure
        if subject not in after.units or after.subj(subject) != subject:
            continue
        if subject in before.units and before.subj(subject) == subject:
            continue
        admitted = State(state.h, position)
        integration = state.h.integrations.get(position)
        x = transformation_of(admitted, integration.transformation) if integration is not None else None
        e = admitted.enactment(x.id) if x is not None else None
        if x is None or e is None:
            return position, None
        historical = frame_at(state.h, position - 1, x, e)
        return position, historical.structural.source_subject(subject)
    return None


def conditions(head: Any, frame: Any) -> tuple[CutoverConditions, ...]:
    """7b-i-R2–R7: read H at n, and exact final Y/F, never submitted request evidence.

    No record means no requested cutover, not a synthetic missing-decision wait.
    Admission-time schema, signature, designation and window are 7a's owners;
    lifecycle facts have no Support.current/S2 currency requirement.
    """

    from ssds.content import TreeView
    from .enactment import enactment_preflight
    from .frames import frame_state
    from .legacy_release import eligible_releases
    from .reconstruction import reconstruction_status
    from .state import RECONSTRUCTION_STATUSES, T
    from .support import Support

    state = head.s
    if frame.h is not state.h or frame.n != state.n:
        raise ValueError("cutover conditions require the held prefix and its final frame")
    facts = records(state, frame.enactment) if frame.enactment is not None else ()
    if not facts:
        return ()
    framed = frame_state(state.h, state.n, frame.x.id, state, transformation=frame.x)
    final = Support(framed) if framed is not None else None
    proofs = {proof.subject: proof for proof in enactment_preflight(head, frame)}
    # The old owned scope must not be replaced with the candidate declaration:
    # an equivalence relates revisions of one scope, never two different scopes.
    base = TreeView(frame.base_tree, frame.head_view.structure, state.h.manifest_path)
    out = []
    for fact in facts:
        record = fact.record
        subject = record["fields"]["subject"]
        status = reconstruction_status(head, subject)
        minimum = state.policy.reconstruction_minimum(state.view.structure.domain(subject))
        before, after = frame.rev_f(base, subject), frame.rev_f(frame.view, subject)
        same_scope = base.scope_id(subject) == frame.view.scope_id(subject)
        unchanged = same_scope and before is not None and before == after
        equivalences = tuple(rid for rid in state.of_kind("EQUIVALENCE") if final is not None
                             and same_scope and state.record(rid)["target"] == {
                                 "unit": subject, "from": before, "to": after, "class": "MIGRATION"}
                             and state.record(rid)["outcome"] == "EQUIVALENT" and final.current(rid) == T)
        proof = proofs.get(subject)
        promotion = _promotion(state, subject)
        unresolved = promotion is not None and promotion[1] is None
        required = state.mode(subject) == "LEGACY" and promotion is not None and (unresolved or state.h.mode(
            promotion[0] - 1, promotion[1])["mode"] == "LEGACY")
        releases = tuple(rid for rid, _ in eligible_releases(head, subject, subject, frame, carried=True)) \
            if required and not unresolved else ()
        acting = frame.exists and frame.cutovers.get(subject) == fact
        out.append(CutoverConditions(
            subject, record["id"], status, minimum, (before, after), equivalences,
            proof.acceptance if proof is not None else None, promotion, required, releases,
            (minimum is not None and RECONSTRUCTION_STATUSES.index(status.status) >= RECONSTRUCTION_STATUSES.index(minimum),
             unchanged or bool(equivalences), proof is not None and not proof.waiting_for,
             not required or bool(releases), acting, acting),
            state.view.structure.kind(subject) == "PLAN" and state.policy.get("plan", "acceptors", None) is None))
    return tuple(out)


def staged_integrations(frame: Any) -> tuple[str, ...]:
    """Retain 7a-R8 for forms outside the resume handoff's D1-D4 build.

    PLAN proceeds: its own units' mode is authorized by its acting record through
    the shared write-scope predicate (``writescope.cutover_authorized``; SD-260,
    7b-i-R13), and every other plan write keeps the ordinary refusal. Other kinds
    remain staged, even when SD-256's explicit minimum supplies condition 1.
    """
    return tuple(s for s in frame.cutovers if frame.structure.kind(s) not in ("D1", "D2", "D3", "D4", "PLAN"))


def integration_effect(history: Any, position: int, admission: Any) -> dict[str, dict[str, str]]:
    """R9: validate a cutover on k-1 and exact Y, before folding any effect at k.

    This is shared derivation, independent of Admission and of future tenure
    binding. Ordinary integrations and records-only entries add no cutover.
    """
    from .frames import integration_fields, integration_frame_at, integration_target
    from .publication import Undecidable
    from .support import Support

    before = State(history, position - 1)
    integrating = admission.get("integrates")
    if not integrating:
        return {}
    selected = None
    for original in history._submitted:
        x = transformation_of(before, original)
        enactment = before.enactment(original)
        if enactment is None or not records(before, enactment):
            continue
        y = integration_target(history, history.head(before.n), x)
        if integrating == original or y is not None and integrating == y.id \
                or history.rebased(integrating, before.n) == original:
            selected = (y, enactment)
            break
    if selected is None:
        return {}
    y, enactment = selected
    problem = None
    if y is None or enactment in before.integrated:
        problem = "no pending integration target"
    else:
        frame = integration_frame_at(history, before.n, y, enactment)
        expected, _ = integration_fields(frame, history.head(before.n))
        if staged_integrations(frame):
            problem = "SCHEMA_UNSUPPORTED: cutover form remains outside the D1-D4 build"
        elif admission["base_commit"] != history.head(before.n) or any(
                admission[key] != value for key, value in expected.items()):
            problem = "integration identity/effect differs from final Y"
        elif not frame.exists:
            problem = "structural " + ",".join(sorted({f.code for f in frame.structural.findings}))
        else:
            failed = [(q.subject, q.missing) for q in conditions(Support(before), frame) if q.missing]
            if failed:
                problem = f"ENACTMENT_CUTOVER missing {failed}"
    if problem is not None:
        raise Undecidable(f"unsupported cutover integration at position {position}: {problem}")
    return {subject: dict(fact.record["fields"]["to"]) for subject, fact in frame.cutovers.items()}
