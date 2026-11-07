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
3. a demonstrated fall, a frame realization of ``e`` by ``X``'s enactment whose assessment fails, or a fall the frame
   computes from existing records that no derived route could answer: ``REGRESSION`` (a merit code);
4. a fall only for want of a frame realization of ``e`` or its assessment, where the frame derives the route that
   answers it (``e`` is required there): ``OBLIGATION_EVIDENCE_UNRERUN`` (non-merit, SD-167).

A judgment the request makes non-current is no regression (§8.3 step 8's last sentence): only evidence terms are
read here. Derivation owns these facts; Admission's ``step8_codes`` maps them to its codes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .frames import in_enactment_frame
from .realization import reads_units
from .state import F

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
    """(an assessed complete frame realization of ``e`` by ``X``'s enactment exists, one of them failing)."""

    s, a = framed.s, framed.a
    assessed = failing = False
    for rid in s.of_kind("REALIZATION"):
        record = s.record(rid)
        if record["outcome"] != "COMPLETE" or not in_enactment_frame(s, record["frame"], x) or e not in _tokens(s, rid):
            continue
        for y in a.by_obligation.get(e, []):
            if s.record(y)["target"].get("realization") == rid and s.acts(y):
                assessed = True
                failing = failing or a.failing(y)
    return assessed, failing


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


def _qual_verdict(head: Any, framed: Any, x: str, subject: str, e: str) -> str | None:
    """R65 on one obligation ``e`` of ``qual``: None when its undisputed meet does not fall; ``UNRERUN`` when it
    falls only because failures stale at the head are no longer stale in the frame for want of a frame realization
    of ``e`` the frame derives (``e`` is required there, none is assessed, and no such failure's own realization
    holds on the frame's tree, which would revive it); otherwise ``REGRESSION`` (a failing frame rerun, a revived
    failure, or a disposition the frame makes non-current: SC2)."""

    if _undisputed(framed, subject, e) >= _undisputed(head, subject, e):
        return None
    assessed, failing = _frame_runs(framed, x, e)
    fs, fa = framed.s, framed.a
    routed = subject in fs.view.structure.units and e in fs.evidence.required(subject)
    if failing or assessed or not routed:
        return "REGRESSION"
    was = set(head.a.adverse(subject, e, head.base, _value(head)))
    new = [y for y in fa.adverse(subject, e, framed.base, _value(framed)) if y not in was]
    if not new:
        return "REGRESSION"  # the same failures, a lower disposition: computed from existing records (SC2)
    for y in new:
        real = fa.real(y)
        if real is None or fa.on_minus(real, fs.view.tree):
            return "REGRESSION"  # the candidate's content revives the failure
    return "UNRERUN"


def collateral(head: Any, framed: Any, x: str, written: set[str]) -> list[Fall]:
    """Every affected term that falls between the head (``head``, an admitted ``Support``) and the frame
    (``framed``, ``D_n[Y]``'s ``Support``) for a request integrating ``X`` (``x``) with effect-keyed write set
    ``written``, each with its verdict. Empty when step 8 holds."""

    s = head.s
    affected: set[str] = set()
    for rid in s.of_kind("REALIZATION"):
        if reads_units(s, rid, written):
            affected |= _tokens(s, rid)
    if not affected:
        return []
    exempt = _exempt(head, framed, x, written)
    fs = framed.s
    out: list[Fall] = []
    for subject in sorted(u for u, unit in s.view.structure.units.items() if unit.subject):
        if subject in exempt:
            continue
        for e in sorted(set(s.evidence.required(subject)) & affected):
            h, f = _ev(head, subject, e), _ev(framed, subject, e)
            if h == F or f >= h:
                continue
            assessed, failing = _frame_runs(framed, x, e)
            routed = subject in fs.view.structure.units and e in fs.evidence.required(subject)
            if failing or not routed:
                verdict = "REGRESSION"  # a failing frame run, or a fall no derived route could answer
            elif assessed:
                # a passing frame run assessed and still falling: unavailable artifacts cap it at P (a custody wait);
                # any other fall is computed from existing records
                verdict = "UNRERUN" if f > F else "REGRESSION"
            else:
                verdict = "UNRERUN"  # the frame's REALIZE and ASSESS answer it
            out.append(Fall(subject, "ev", e, h, f, verdict))
        reads_qual = any(head.a.about(y, subject) for e in affected for y in head.a.by_obligation.get(e, [])) or any(
            framed.a.about(y, subject) for e in affected for y in framed.a.by_obligation.get(e, []))
        if not reads_qual:
            continue
        h, f = _qual(head, subject), _qual(framed, subject)
        if h == F or f >= h:
            continue
        verdicts = [_qual_verdict(head, framed, x, subject, e) for e in sorted(_failure_obligations(framed, subject)
                                                                             | _failure_obligations(head, subject))]
        verdicts = [v for v in verdicts if v is not None]
        # each obligation whose undisputed meet falls is judged on its own (R65): a fall a derived rerun answers waits,
        # any other is demonstrated; a qual fall with no obligation falling alone is computed from existing records
        out.append(Fall(subject, "qual", None, h, f,
                        "UNRERUN" if verdicts and all(v == "UNRERUN" for v in verdicts) else "REGRESSION"))
    return out


__all__ = ["Fall", "collateral"]
