"""Stage S proposal model. Runtime derivation and signed Admission remain separate."""

from dataclasses import dataclass

NOTICE = frozenset({"report-notice", "held-chain-notice", "plan-notice", "disagreement-notice", "delegate-notice"})
RESPONSES = frozenset({"report-question", "report-escalation", "item-escalation"})
REDIRECTABLE = frozenset({"report-notice", "report-escalation", "item-escalation"})


@dataclass(frozen=True)
class Attention:
    identity: str
    kind: str
    floor: bool = False
    report: str | None = None
    active: bool = True
    target_changed: bool = False


@dataclass(frozen=True)
class Decision:
    target: str
    outcome: str
    report_identity: str | None = None
    successor: str | None = None
    human: bool = True
    in_force: bool = True
    evidence: bool = False


@dataclass(frozen=True)
class Successor:
    matters: frozenset[str]
    current: bool
    qualified: bool
    covered: bool = False


def _would_cycle(source: str, successor: str, accepted_edges: dict[str, str]) -> bool:
    current, visited = successor, {source}
    while current is not None:
        if current in visited:
            return True
        visited.add(current)
        current = accepted_edges.get(current)
    return False


def admission(attention: Attention, decision: Decision, routes: dict[str, Successor],
              accepted_edges: dict[str, str]) -> str:
    if (not attention.active or not decision.human or decision.target != attention.identity
            or decision.report_identity != attention.report):
        return "REFUSE"
    if decision.outcome == "ACKNOWLEDGE":
        return "CLOSE" if attention.kind in NOTICE else "RECORD"
    if decision.outcome == "ANSWER":
        if not decision.evidence:
            return "REFUSE"
        return "CLOSE" if attention.kind in NOTICE | RESPONSES else "RECORD"
    if decision.outcome == "MOOT":
        return "CLOSE" if attention.report and attention.target_changed and decision.evidence else "REFUSE"
    if decision.outcome == "REDIRECT" and not attention.floor and attention.kind in REDIRECTABLE:
        route = routes.get(decision.successor)
        if (route and route.current and route.qualified and attention.identity in route.matters
                and not _would_cycle(attention.identity, decision.successor, accepted_edges)):
            return "CLOSE"
    return "REFUSE"


def replay(attention: Attention, closing: Decision | None, routes: dict[str, Successor]) -> str:
    if not attention.active:
        return "INACTIVE"
    if closing is None or not closing.in_force or closing.target != attention.identity:
        return "OPEN"
    if closing.outcome == "REDIRECT":
        route = routes.get(closing.successor)
        if route is None or not (route.current or route.covered):
            return "OPEN"
    return "CLOSED"
