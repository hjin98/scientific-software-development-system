"""Step 8's facts: no collateral regression (catalogue §8.3 step 8, R15; the integration design I7, revisions 8-9;
SD-172; gate-lift plan §4.7, R65).

The affected terms are those of every subject whose ``ev`` or ``qual`` reads an evidence obligation ``e`` (retired
ones included, SD-172) of which some realization admitted at the head reads a unit of the request's effect-keyed
write set (``reads_units``, catalogue §8.3 step 8's "its realizations' execution bases or readings read a unit the
request changes"). Each term passing at the head (``T`` or ``P``) is compared with its value in ``D_n[Y]``, in R65's
order:

1. the subject is exempt (a current prospective acceptance, with every required gate, of a D1-D3 revision the
   request integrates, reached from the subject by prerequisites): met;
2. no fall (the frame value is at least the head value; ``T`` to ``P`` is a fall): met;
3. a demonstrated fall: a frame realization of ``e`` by ``X``'s enactment, holding in the frame by its roles, whose
   assessment fails; a failure's disposition the frame lowers (SC2); a failure the candidate revives; or any fall no
   derived route could answer: ``REGRESSION`` (a merit code);
4. a fall only for want of a frame realization of ``e``, its assessment or its custody, where the frame derives the
   route that answers it (some subject requires ``e`` there): ``OBLIGATION_EVIDENCE_UNRERUN`` (non-merit, SD-167).
   Each cause of a falling term is classified; any demonstrated cause decides.

A judgment the request makes non-current is no regression (§8.3 step 8's last sentence): only evidence terms are
read here. Derivation owns these facts; Admission's ``step8_codes`` maps them to its codes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .frames import in_enactment_frame
from .realization import reads_units
from .state import F, P

AUTHORITY_KINDS = ("D1", "D2", "D3")


@dataclass(frozen=True)
class Fall:
    subject: str
    term: str  # "ev" or "qual"
    obligation: str | None  # the evidence obligation for ev; None for qual
    head: int
    frame: int
    verdict: str  # "REGRESSION" or "UNRERUN"


def _value(support: Any):
    return lambda node: support.values.get(node, F)


def _tokens(state: Any, rid: str) -> set[str]:
    target = state.record(rid).get("target") or {}
    spec = (target.get("spec") or {}).get("unit")
    return {state.evidence.token(c["unit"], spec) for c in target.get("claim") or []
            if isinstance(c, dict) and isinstance(c.get("unit"), str) and isinstance(spec, str)}


def _ev(support: Any, subject: str, e: str) -> int:
    if subject not in support.s.view.structure.units:
        return F
    return support.a.ev(subject, e, _value(support), support.base, support.j.nonind)


def _qual(support: Any, subject: str) -> int:
    if subject not in support.s.view.structure.units:
        return F
    return support.a.qual(subject, _value(support), support.base, support.j.nonind)


def _frame_runs(framed: Any, x: str, e: str) -> tuple[bool, bool]:
    """(an assessed complete frame realization of ``e`` by ``X``'s enactment exists, one of them failing), counting
    only realizations that hold in ``D_n[Y]`` by their roles (R59): a frame run a later head move left behind is not
    the rerun (L5's same-family check B2)."""

    s, a = framed.s, framed.a
    assessed = failing = False
    for rid in s.of_kind("REALIZATION"):
        record = s.record(rid)
        if record["outcome"] != "COMPLETE" or not in_enactment_frame(s, record["frame"], x) or e not in _tokens(s, rid) \
                or framed.current(rid) == F:
            continue
        for y in a.by_obligation.get(e, []):
            if s.record(y)["target"].get("realization") == rid and s.acts(y):
                assessed = True
                failing = failing or a.failing(y)
    return assessed, failing


def _routed(head: Any, framed: Any, x: str, e: str, workflow: Any = None) -> bool:
    """The frame derives a route for ``e``: ``e`` is in the population its evidence routes range over (R58: every
    subject's required evidence in ``D_n[Y]`` and the pending candidate's contract specifications; L5's re-check M3),
    read from the route owner, ``Workflow.frame_evidence_population``. Outside a pending candidate's frame, the
    subjects' requirements in the frame."""

    from .workflow import Workflow

    if workflow is None:
        workflow = head.__dict__.get("_step8_workflow")
        if workflow is None:
            workflow = head.__dict__["_step8_workflow"] = Workflow(head)
    population = workflow.frame_evidence_population(x)
    if population is None:
        population = Workflow(framed).evidence_population()
    return e in population


def _exempt(head: Any, framed: Any, x: str, written: set[str]) -> set[str]:
    """The subjects exempt from the comparison: those reaching, by prerequisites (subject to object, transitively),
    a D1-D3 subject the request changes whose revision has, in its frame, a current prospective acceptance and every
    gate its domain requires (§8.3 step 8)."""

    s = head.s
    structure = s.view.structure
    authorities = set()
    for unit in written:
        subject = structure.subj(unit) if unit in structure.units else None
        if subject is None or structure.kind(subject) not in AUTHORITY_KINDS:
            continue
        domain = structure.domain(subject)
        gates = s.policy.get(domain, "gates") or ()
        if head.prospectively_accepted(x, subject) and all(
                framed.gterm(subject, g, _value(framed)) > F for g in gates):
            authorities.add(subject)
    if not authorities:
        return set()
    from .vocabulary import VOCABULARY

    classes = frozenset(v.completeness for v in VOCABULARY.values() if v)
    out = set()
    for subject in (u for u, unit in structure.units.items() if unit.subject):
        seen, frontier = {subject}, [subject]
        while frontier:
            here = frontier.pop()
            for nxt in s.s0.prerequisites(here, classes):
                if nxt in authorities:
                    out.add(subject)
                    frontier = []
                    break
                if nxt not in seen:
                    seen.add(nxt)
                    frontier.append(nxt)
    return out


def _failure_obligations(support: Any, subject: str) -> set[str]:
    """The evidence obligations whose failures ``qual`` of ``subject`` reads (§5.5), retired ones included."""

    a = support.a
    return {e for e, records in a.by_obligation.items()
            if any(a.failing(y) and a.starts(y) and a.about(y, subject) for y in records)}


def _undisputed(support: Any, subject: str, e: str) -> int:
    return support.a.undisputed(subject, e, _value(support), support.base, support.j.nonind)


def _undisputed_verdict(head: Any, framed: Any, x: str, subject: str, e: str, workflow: Any = None) -> str | None:
    """R65 items 3-4 on the failures of one obligation ``e`` about ``subject`` (``undisputed``, the part of ``ev`` and
    ``qual`` failures cap): None when it does not fall. Every failure that causes the fall (its frame cap
    ``max(P, disp)`` is below the head value) is classified, and any demonstrated cause decides (L5's checks K1/B1):

    * a failing frame rerun of ``e`` (current in the frame): ``REGRESSION``;
    * a failure adverse at the head whose disposition the frame lowers (SC2): ``REGRESSION``;
    * a failure newly adverse in the frame that was not stale at the head, or whose own realization holds on the
      frame's tree (the candidate revives it): ``REGRESSION``;
    * a failure stale at the head, no longer stale in the frame only for want of a run on its tree (or its custody):
      a wait, ``UNRERUN`` when the frame derives a route for ``e``, else ``REGRESSION`` (no route could answer it)."""

    h = _undisputed(head, subject, e)
    if _undisputed(framed, subject, e) >= h:
        return None
    if _frame_runs(framed, x, e)[1]:
        return "REGRESSION"
    fs, fa, ha = framed.s, framed.a, head.a
    value_f, value_h = _value(framed), _value(head)
    was = set(ha.adverse(subject, e, head.base, value_h))
    waits = False
    for y in fa.adverse(subject, e, framed.base, value_f):
        if max(P, fa.disposition(y, value_f, framed.base, framed.j.nonind)) >= h:
            continue  # not a cause of the fall
        if y in was:
            return "REGRESSION"  # the same failure under a lower disposition (SC2)
        real = fa.real(y)
        if not ha.stale(y, head.base, value_h) or real is None or fa.on_minus(real, fs.view.tree):
            return "REGRESSION"
        waits = True
    if waits:
        return "UNRERUN" if _routed(head, framed, x, e, workflow) else "REGRESSION"
    return "REGRESSION"  # a fall with no waiting cause is computed from existing records


def collateral(head: Any, framed: Any, x: str, written: set[str], workflow: Any = None) -> list[Fall]:
    """Every affected term that falls between the head (``head``, an admitted ``Support``) and the frame
    (``framed``, ``D_n[Y]``'s ``Support``) for a request integrating ``X`` (``x``) with effect-keyed write set
    ``written``, each with its verdict. Empty when step 8 holds. ``workflow``: the head's ``Workflow`` when the caller
    has one (the route owner ``_routed`` reads)."""

    s = head.s
    affected: set[str] = set()
    for rid in s.of_kind("REALIZATION"):
        if reads_units(s, rid, written):
            affected |= _tokens(s, rid)
    if not affected:
        return []
    exempt = _exempt(head, framed, x, written)
    out: list[Fall] = []
    for subject in sorted(u for u, unit in s.view.structure.units.items() if unit.subject):
        if subject in exempt:
            continue
        for e in sorted(set(s.evidence.required(subject)) & affected):
            h, f = _ev(head, subject, e), _ev(framed, subject, e)
            if h == F or f >= h:
                continue
            # ev = min(passing best, undisputed): a fall of the failures' part is classified by its causes; a fall
            # of the passing part alone is only for want of a frame run (or its custody) the frame derives
            verdict = _undisputed_verdict(head, framed, x, subject, e, workflow)
            if verdict != "REGRESSION":
                failing = _frame_runs(framed, x, e)[1]
                verdict = "REGRESSION" if failing or not _routed(head, framed, x, e, workflow) else "UNRERUN"
            out.append(Fall(subject, "ev", e, h, f, verdict))
        reads_qual = any(head.a.about(y, subject) for e in affected for y in head.a.by_obligation.get(e, [])) or any(
            framed.a.about(y, subject) for e in affected for y in framed.a.by_obligation.get(e, []))
        if not reads_qual:
            continue
        h, f = _qual(head, subject), _qual(framed, subject)
        if h == F or f >= h:
            continue
        verdicts = {_undisputed_verdict(head, framed, x, subject, e, workflow)
                    for e in sorted(_failure_obligations(framed, subject) | _failure_obligations(head, subject))}
        out.append(Fall(subject, "qual", None, h, f, "UNRERUN" if verdicts == {"UNRERUN"}
                        or verdicts == {"UNRERUN", None} else "REGRESSION"))
    return out


__all__ = ["Fall", "collateral"]
