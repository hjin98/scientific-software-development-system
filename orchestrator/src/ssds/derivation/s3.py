"""S3, the consequence tier: integrity findings, the Phase D obligations and views (catalogue §5.7-§5.9, §23.6).

S3 reads S0-S2 and nothing below reads it. Phase D derives the kernel the
read-only system needs: integrity findings (an ``INTEGRITY_HALT`` from the
first authenticated corrupt entry, admitted structure failing its static
checks, and each forced support component of §5.6, ordinary or integrity by
the edges it passes through), the ill-formedness and quarantine that S2
already enforced, explained here, one intake obligation per quarantined
delta, one ``REQUALIFY`` obligation per permissive record or relaxer in effect
at a loss boundary's retained head and withheld now, and whether a view may
make a current assertion. Readiness, discharge, routing and briefs are later
phases' S3 queries over the same strata.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from functools import cached_property
from typing import Any

from ssds import analyzers
from ssds.content import Structure, static_errors

from .outcomes import adverse
from .state import F, State
from .support import EVALUATED, Node, Support

CRITICAL = "CRITICAL"
ORDINARY = "ORDINARY"


class FindingCode(StrEnum):
    INTEGRITY_HALT = "INTEGRITY_HALT"
    LATE_PUBLICATION = "LATE_PUBLICATION"
    ENTRY_SHAPE = "ENTRY_SHAPE"
    ADMITTED_STRUCTURE = "ADMITTED_STRUCTURE"
    SUPPORT_CYCLE = "SUPPORT_CYCLE"
    ILL_FORMED = "ILL_FORMED"
    QUARANTINED = "QUARANTINED"
    ABANDONED_ENTRIES_SURFACED = "ABANDONED_ENTRIES_SURFACED"


class LedgerObligationKind(StrEnum):
    INTEGRITY = "INTEGRITY"
    INTAKE = "INTAKE"
    REQUALIFY = "REQUALIFY"


@dataclass(frozen=True, order=True)
class Finding:
    code: str
    attention: str  # CRITICAL for every integrity finding
    about: tuple[str, ...]
    detail: str

    @property
    def integrity(self) -> bool:
        return self.attention == CRITICAL


@dataclass(frozen=True, order=True)
class Obligation:
    kind: str
    about: tuple[str, ...]
    detail: str


def corrupt_from(history: Any, position: int) -> int | None:
    """The first corrupt entry at or before ``position`` (§5.7; gate-lift plan R116), read from the S0 history alone:
    an entry-shape violation (``Publication.violations``, R100's definite no) or an integration R97 cannot match
    (``History.corrupt_through``). It reads a tree only where one of those questions needs it (an equivalence, a
    readback), so a caller may ask it over the ledger repository's retained content (L7c's checks, K1)."""

    from .publication import publication_at

    # each bounded at the position: no later entry is read (review of 741da124, K2)
    found = set(publication_at(history, position).violations) | set(history.corrupt_through(position))
    return min(found) if found else None


def abandoned_surfaced(record: Any, entries: Iterable[Any]) -> tuple[Finding, Obligation]:
    """§23.8's critical finding and its obligation: ``entries``, which the admitted recovery entry ``record`` abandoned,
    surfaced in a copy of the ledger. They are shown with the refusal of that copy and are no part of a derived state
    (Phase H HR33)."""

    entries = list(entries)
    about = tuple(f"{e.position} {e.digest}" for e in (record, *entries))
    detail = f"abandoned entries surfaced in the source, at {', '.join(str(e.position) for e in entries)}: the " \
             f"{record.lifecycle['kind']} at {record.position} abandoned them (§23.8)"
    code = FindingCode.ABANDONED_ENTRIES_SURFACED.value
    return Finding(code, CRITICAL, about, detail), \
        Obligation(LedgerObligationKind.INTEGRITY.value, about, f"{code}: {detail}")


class Consequences:
    """The S3 kernel of one derived state."""

    def __init__(self, support: Support) -> None:
        self.support = support
        self.s: State = support.s
        self.h = support.s.h

    # -- views (§5.8, §5.9) ---------------------------------------------------------------------

    @cached_property
    def historical(self) -> bool:
        """A view at a position before the chain's last authenticated entry claims no currentness."""

        return self.s.n < len(self.h.chain.entries) - 1

    @cached_property
    def missing_analyzers(self) -> frozenset[str]:
        """Analyzers the ruleset in force pins that this host does not hold (§5.9): it holds the extension analyzers
        and the system readers (C3, SD-149), so a pin naming the PEM reader withholds nothing here."""

        held = frozenset(analyzers.ANALYZER_SET.values()) | frozenset(analyzers.SYSTEM_READERS)
        return frozenset(self.s.analyzer_set) - held

    @cached_property
    def corrupt_from(self) -> int | None:
        """The first corrupt entry at or before this view (§5.7; gate-lift plan R116): an entry-shape violation
        (``Publication.violations``, R100's definite no) or an integration R97 cannot match (``History.corrupt``).
        A view before it does not see it (R79's bound); derivation still reads it, since ``chain.halt`` does not move."""

        return corrupt_from(self.h, self.s.n)

    @cached_property
    def assertion_withheld(self) -> tuple[str, ...]:
        """Why this view makes no current assertion; empty when it may."""

        chain = self.h.chain
        reasons = []
        if chain.halt is not None:
            reasons.append(f"INTEGRITY_HALT from position {chain.halt}")
        if self.corrupt_from is not None:  # every current assertion at or after a corrupt entry (§5.7; R116)
            reasons.append(f"INTEGRITY_HALT from position {self.corrupt_from}: a corrupt entry")
        if chain.unreadable is not None:
            reasons.append(f"unreadable schema version from position {chain.unreadable}")
        if self.missing_analyzers:
            reasons.append("missing analyzers: " + ", ".join(sorted(self.missing_analyzers)))
        if self.historical:
            reasons.append(f"historical view at position {self.s.n}")
        if self.s.frame is not None:
            reasons.append(f"frame of {self.s.frame.x.id}")
        return tuple(reasons)

    @property
    def current_assertion(self) -> bool:
        return not self.assertion_withheld

    # -- integrity and ordinary findings (§5.6, §5.7) --------------------------------------------

    @cached_property
    def findings(self) -> tuple[Finding, ...]:
        out: list[Finding] = []
        chain = self.h.chain
        if chain.halt is not None:  # raised in every view, historical ones included
            out.append(Finding(FindingCode.INTEGRITY_HALT.value, CRITICAL, (str(chain.halt),),
                               "; ".join(chain.halt_reasons)))
        from .publication import publication_at

        published = publication_at(self.h, self.s.n)  # bounded at the view (R79)
        for n in published.late:  # §22.2: an overtaken admission published late
            out.append(Finding(FindingCode.LATE_PUBLICATION.value, CRITICAL, (str(n),),
                               "an overtaken admission's effect landed later"))
        for m in published.violations:  # §22.1: derivation treats a violating entry as corrupt
            out.append(Finding(FindingCode.ENTRY_SHAPE.value, CRITICAL, (str(m),),
                               "obs differs from the expected head, not absorbed"))
        if self.corrupt_from is not None:  # §5.7: INTEGRITY_HALT from the first corrupt entry (R116)
            out.append(Finding(FindingCode.INTEGRITY_HALT.value, CRITICAL, (str(self.corrupt_from),),
                               "a corrupt entry: an obs that is neither E nor an equivalent publication, or an "
                               "integration no submission's spec matches"))
        for error in static_errors(Structure(dict(self.h.sigma(self.s.n)))):
            out.append(Finding(FindingCode.ADMITTED_STRUCTURE.value, CRITICAL, (error.unit,), f"{error.code}: {error.detail}"))
        for component in self.support.forced:
            members = tuple(f"{kind}:{key}" for kind, key in sorted(component))
            if self._extensible(component):
                out.append(Finding(FindingCode.SUPPORT_CYCLE.value, ORDINARY, members, "through absorbed content"))
            else:
                out.append(Finding(FindingCode.SUPPORT_CYCLE.value, CRITICAL, members, "not reachable from absorbed content"))
        for defect in self.s.s0.defects:
            out.append(Finding(FindingCode.ILL_FORMED.value, ORDINARY, (defect.unit,), f"{defect.code}: {defect.detail}"))
        for key in sorted(self.s.s0.quarantine):
            out.append(Finding(FindingCode.QUARANTINED.value, ORDINARY, key,
                               "observed declaration differs from effective structure"))
        return tuple(sorted(set(out)))

    def _extensible(self, component: frozenset[Node]) -> bool:
        """A cycle through an ``about`` term or a bounding completeness edge (§5.6 items 2 and 4).

        Those edges are the support graph's ``valid(s)`` edges that §6 adds
        (assessments, dispositions and the completeness judgments bounding
        their observations); they are the only ones absorbed content can extend
        without a new record. Every other cycle arises only from corrupt input.
        """

        support = self.support
        for kind, key in component:
            if kind != "valid":
                continue
            for target in set(support.a.support_nodes(key)):
                if ("current", target) in component:
                    return True
        return False

    # -- obligations (§5.8, §23.6) -----------------------------------------------------------

    @cached_property
    def obligations(self) -> tuple[Obligation, ...]:
        out = [
            Obligation(LedgerObligationKind.INTEGRITY.value, f.about, f"{f.code}: {f.detail}")
            for f in self.findings if f.integrity
            and not (f.code == FindingCode.LATE_PUBLICATION.value and self._late_decided(f.about))
        ]
        out += self.intake
        out += self.requalify
        return tuple(sorted(set(out)))

    def _late_decided(self, about: tuple[str, ...]) -> bool:
        """``INTEGRITY(f)`` of a late publication is answered once its attention's decision counts (gate-lift plan
        R83): that decision is its human part, and the ``COORDINATE`` a ``REJECT`` derives its principal part."""

        from .reports import Reports
        from .workflow import Workflow

        return Reports(Workflow(self.support)).late_answer(int(about[0])) is not None

    @cached_property
    def intake(self) -> tuple[Obligation, ...]:
        """One ``INTAKE`` per intake object, keyed by the object (Manual §18.2; Phase G plan reading GR14, Phase F
        review N2): ``("delta", absorption, unit, field)`` per quarantined delta, the absorption ``""`` when no
        absorption began the key's current run (an unparsed manifest, F21), and ``("change", absorption)`` per
        foreign change. They schedule and explain only (§18.5); nothing below reads them."""

        out = []
        for key in sorted(self.s.s0.quarantine):
            delta = self.s.current_delta(key)
            out.append(Obligation(LedgerObligationKind.INTAKE.value, ("delta", delta[0] if delta else "", *key),
                                  "quarantined delta" if delta else "quarantined key; no absorption began its run"))
        for change in self.s.foreign_changes:
            uncovered = self.s.uncovered(change)
            out.append(Obligation(LedgerObligationKind.INTAKE.value, ("change", change.absorption),
                                  f"foreign change at position {change.position}: {len(change.paths)} changed or "
                                  f"added, {len(change.removed)} removed, {len(uncovered)} uncovered"))
        from .offers import admitted_offer_position

        for rid in self.s.of_kind("INTAKE_OFFER"):
            position = admitted_offer_position(self.support, rid)
            if position is not None:
                out.append(Obligation(LedgerObligationKind.INTAKE.value, ("offer", rid),
                                      f"offered change at position {position}"))
        return tuple(out)

    @cached_property
    def requalify(self) -> tuple[Obligation, ...]:
        """One per permissive record or relaxer in effect at a boundary's retained head and withheld now.

        Computed by comparing derivation at the retained head ``R`` with
        derivation now. A fresh record of the same kind on the same target,
        admitted after the boundary and current (a relaxer: in force), is the
        requalification that ends the obligation.
        """

        s = self.s
        out: list[Obligation] = []
        for loss in s.of_kind("LEDGER_LOSS"):
            boundary = s.position_of(loss)
            retained = s.record(loss)["fields"]["retained"].get("position", boundary - 1)
            if not 0 <= retained < boundary:
                continue
            then = Support(State(self.h, retained))
            for rid in then.s.records:
                if s.cont(rid):
                    continue
                record = s.record(rid)
                if self._permissive(record):
                    if then.current(rid) == F or self._requalified(rid, boundary, lambda y: self.support.current(y) > F):
                        continue
                elif then.s.relaxer(rid):
                    if not then.s.in_force(rid) or self._requalified(rid, boundary, s.in_force):
                        continue
                else:
                    continue
                out.append(Obligation(LedgerObligationKind.REQUALIFY.value, (rid,),
                                      f"{record['kind']} withheld by the boundary at {boundary}"))
        return tuple(out)

    @staticmethod
    def _permissive(record: dict[str, Any]) -> bool:
        """Polarity (§5.4, §23.6): support-tier and observation records other than adverse outcomes."""

        if record["kind"] not in EVALUATED or adverse(record):
            return False
        if record["kind"] in ("NON_AUTHORSHIP_ATTESTATION", "LINEAGE_ATTESTATION"):
            return False  # its one effect is a classification fixed at admission, an S0 fact no boundary withholds
        return not (record["kind"] == "EVIDENCE_ASSESSMENT" and record["outcome"] != "PASS")

    def _requalified(self, rid: str, boundary: int, holds) -> bool:
        s = self.s
        record = s.record(rid)
        return any(s.position_of(y) > boundary and s.record(y)["target"] == record["target"] and holds(y)
                   for y in s.of_kind(record["kind"]) if y != rid)

    # -- the canonical summary the Interface renders (Phase E) and the determinism tests compare -----

    def snapshot(self) -> dict[str, Any]:
        """Every derived value of this view, as plain data in a fixed order."""

        support = self.support
        return {
            "position": self.s.n,
            "head": self.s.h.head(self.s.n),
            "assertion_withheld": list(self.assertion_withheld),
            "current": {rid: support.current(rid) for rid in sorted(self.s.records)
                        if self.s.record(rid)["kind"] in EVALUATED},
            "valid": {u: support.valid(u) for u in sorted(self.s.view.structure.units)
                      if self.s.view.structure.units[u].subject},
            "forced": sorted(sorted(f"{k}:{v}" for k, v in c) for c in support.forced),
            "findings": [[f.code, f.attention, list(f.about), f.detail] for f in self.findings],
            "obligations": [[o.kind, list(o.about), o.detail] for o in self.obligations],
        }


__all__ = ["CRITICAL", "Consequences", "Finding", "ORDINARY", "Obligation", "abandoned_surfaced"]
