"""Proposed Stage S discriminators. This is not runtime authority."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Attention:
    identity: str
    needs_answer: bool
    floor: bool = False
    report: str | None = None
    triggered: bool = True
    blocked: bool = True


@dataclass(frozen=True)
class Decision:
    target: str
    outcome: str
    report_identity: str | None = None
    successor: str | None = None
    human: bool = True
    in_force: bool = True
    reason: str | None = None


@dataclass(frozen=True)
class Successor:
    matters: frozenset[str]
    current: bool
    qualified: bool
    reaches_back: bool = False


def effect(attention: Attention, decision: Decision, routes: dict[str, Successor]) -> str:
    """Only the proposed decision's effect on delivery of the attention."""
    if not decision.human or decision.target != attention.identity or decision.report_identity != attention.report:
        return "REFUSE"
    if not decision.in_force:
        return "OPEN"
    if decision.outcome == "MOOT":
        return "CLOSED" if attention.report and not attention.floor and not attention.triggered and decision.reason else "REFUSE"
    if decision.outcome == "ACKNOWLEDGE":
        return "OPEN" if attention.needs_answer else "CLOSED"
    if decision.outcome == "ANSWER":
        return "CLOSED" if decision.reason else "REFUSE"
    if decision.outcome == "REDIRECT":
        route = routes.get(decision.successor)
        if attention.floor or route is None or not route.qualified or route.reaches_back or attention.identity not in route.matters:
            return "REFUSE"
        return "CLOSED" if route.current else "OPEN"
    return "REFUSE"
