"""Gate-lift plan Stage S round, batch 10 (L9f): the cutover and rollback forms (S-25 to S-28).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module, and this
module imports nothing from production code.

* S-25, the cutover and rollback record (Manual §19.1, §19.5, §19.7, §0.4 B2/B3; catalogue §7.4, §19.5; A11 §4.6,
  §4.11; register S-5 units row; R157). The shared form for every record with ``NATIVE`` on one side:
  ``{subject|unit, from, to, quiescence}`` into ``NATIVE`` and ``{subject|unit, from, to, baseline}`` out of it.
  ``quiescence`` is a list, possibly empty, of ``{run: {kind, locator}, disposition}`` with no run twice;
  ``baseline`` is ``{protocol, public_source, recovery}``, full commit identities (``public_source`` may be ``NONE``,
  as the release state allows), its ``protocol`` the target ``LEGACY(p)``'s. A subject's rollback goes back to the
  ``LEGACY(p)`` its current ``NATIVE`` tenure was cut over from; a unit's to any ``LEGACY(p)`` subject (§19.1).
* S-26, condition 6: the designated human's signed cutover ``MODE_TRANSITION`` (a "human-gated" lifecycle record,
  Manual §3.5, §19.6, §19.9) is the cutover decision and condition 5's attestation; "the cutover gate" the frame
  derives is the native subject's ordinary gates, and no separate system gate is owed. ``separate_gate`` (C55's
  alternative) is the reading where a ``GATE_DECISION`` on a derived cutover gate is also required.
* S-27, condition 2 on a subject: every unit of ``s`` the carrier changes needs a path of current, unvetoed
  equivalences of a class covering ``MIGRATION`` (catalogue §4.4: ``MIGRATION``, ``EDITORIAL``, ``REPRESENTATION``)
  from its pre-cutover revision to its native one; an unchanged tree holds vacuously; "a separately governed change"
  is a change other than the carrier (``authoring_route``, C57's alternative, lets an ``AUTHOR`` carrier's own
  governance stand for it).
* S-28, template 5 with several uncertainties: on the built rules two can be outstanding at an item-level review (a
  route-1 uncertainty read in the frame drifts between ``REVIEW(X)``'s admission and the integration, in two parts).
  Option A (recommended, C58): an integration waits until a passing review it relies on records the uncertainty in
  the integrating state, and the item-level carry reads only the work the review judges; the carried set is then
  empty on every history.
"""

from __future__ import annotations

import itertools
import re

COMMIT = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
TOKEN = re.compile(r"^[A-Za-z0-9_.:/@+-]{1,200}$")
DISPOSITIONS = frozenset({"DRAINED", "PINNED", "MIGRATED"})
RUN_KINDS = frozenset({"WORKPLAN", "BRANCH", "TASK"})


def L(p: str) -> dict:  # noqa: N802
    return {"mode": "LEGACY", "protocol": p}


def N(ruleset: str = "ssds-rules/4") -> dict:  # noqa: N802
    return {"mode": "NATIVE", "ruleset": ruleset}


U = {"mode": "UNGOVERNED"}
UC = {"mode": "UNCLASSIFIED"}


def is_mode(v) -> bool:
    if not isinstance(v, dict):
        return False
    if v.get("mode") == "LEGACY":
        return set(v) == {"mode", "protocol"} and bool(TOKEN.match(str(v["protocol"])))
    if v.get("mode") == "NATIVE":
        return set(v) == {"mode", "ruleset"} and bool(TOKEN.match(str(v["ruleset"])))
    return v in (U, UC)


def _native(m) -> bool:
    return isinstance(m, dict) and m.get("mode") == "NATIVE"


# ---------------------------------------------------------------- S-25: the closed form


def _quiescence_problem(q, reading: str) -> str | None:
    if not isinstance(q, list):
        return "SCHEMA_RECORD"
    if reading == "nonempty_quiescence" and not q:
        return "SCHEMA_RECORD"
    seen = set()
    for e in q:
        if not isinstance(e, dict) or set(e) != {"run", "disposition"} or e["disposition"] not in DISPOSITIONS:
            return "SCHEMA_RECORD"
        run = e["run"]
        if not isinstance(run, dict) or set(run) != {"kind", "locator"} or run["kind"] not in RUN_KINDS \
                or not isinstance(run["locator"], str) or not 0 < len(run["locator"]) <= 4096:
            return "SCHEMA_RECORD"
        key = (run["kind"], run["locator"])          # exact strings, never normalized
        if key in seen and reading != "duplicates_allowed":
            return "SCHEMA_RECORD"
        seen.add(key)
    return None


def _baseline_problem(b, to, reading: str) -> str | None:
    if not isinstance(b, dict) or set(b) != {"protocol", "public_source", "recovery"}:
        return "SCHEMA_RECORD"
    if not TOKEN.match(str(b["protocol"])):
        return "SCHEMA_RECORD"
    ref = (lambda v: isinstance(v, str) and bool(TOKEN.match(v))) if reading == "ref_names" else \
        (lambda v: isinstance(v, str) and bool(COMMIT.match(v)))
    if not (b["public_source"] == "NONE" or ref(b["public_source"])) or not ref(b["recovery"]):
        return "SCHEMA_RECORD"                        # "never guessed": immutable identities, no ref names
    if b["protocol"] != to["protocol"]:
        return "ENACTMENT_ROLLBACK"                   # the process resumed is the target LEGACY(p)'s
    return None


def record_form(fields: dict, reading: str = "settled") -> str:
    """'OK' or the refusal of a ``MODE_TRANSITION``'s fields at its own admission."""

    keys = set(fields)
    who = "subject" if "subject" in keys else "unit" if "unit" in keys else None
    if who is None or {"subject", "unit"} <= keys:
        return "SCHEMA_RECORD"
    if who == "subject" and keys == {"subject", "mode"}:   # Phase G 6b's form, non-NATIVE only (GR29)
        return "SCHEMA_RECORD" if _native(fields["mode"]) or fields["mode"] == UC else "OK"
    frm, to = fields.get("from"), fields.get("to")
    if not (is_mode(frm) and is_mode(to)) or frm == to:
        return "SCHEMA_RECORD"
    if UC in (frm, to):
        return "REF_MODE"                              # GR29: none into or out of UNCLASSIFIED
    extra = keys - {who, "from", "to"}
    if _native(frm) and _native(to):
        return "SCHEMA_RECORD"                         # a ruleset-only change is neither cutover nor rollback
    if _native(to):
        if "quiescence" not in keys:
            return "OK" if reading == "optional_quiescence" and not extra else "SCHEMA_RECORD"
        if extra != {"quiescence"}:
            return "SCHEMA_RECORD"
        return _quiescence_problem(fields["quiescence"], reading) or "OK"
    if _native(frm):
        if to.get("mode") != "LEGACY":
            return "ENACTMENT_ROLLBACK"                # §19.1: no process resumes in an UNGOVERNED subject
        if "baseline" not in keys:
            return "ENACTMENT_ROLLBACK"                # A11 §4.11: a missing rollback
        if extra != {"baseline"}:
            return "SCHEMA_RECORD"
        return _baseline_problem(fields["baseline"], to, reading) or "OK"
    if who == "subject":
        return "SCHEMA_RECORD"                         # a subject's non-NATIVE move keeps 6b's form
    return "SCHEMA_RECORD" if extra else "OK"


# ---------------------------------------------------------------- S-25: the source mode


def record_admission_source(record_from, mode_at_record, reading: str = "member") -> str:
    """The record's own admission. ``member``: the signed ``from`` must be ``s``'s admitted mode there. ``held``: no
    member; the source mode is read as ``s``'s mode at the record's position."""

    if reading == "member" and record_from != mode_at_record:
        return "REFUSED"
    return "OK"


def frame_exists(record_from, mode_at_record, mode_at_integration, reading: str = "member") -> bool:
    """Catalogue §7.4: a cutover record acting in the frame has ``s``'s admitted mode as its source mode."""

    source = record_from if reading == "member" else mode_at_record
    return source == mode_at_integration


def source_readings_agree() -> bool:
    """Over every admitted history of three modes: the two readings give the same frame."""

    modes = [L("7.2.1"), L("7.1.0"), U]
    for rec_from, at_rec, at_int in itertools.product(modes, repeat=3):
        if record_admission_source(rec_from, at_rec, "member") != "OK":
            continue
        if frame_exists(rec_from, at_rec, at_int, "member") != frame_exists(rec_from, at_rec, at_int, "held"):
            return False
    return True


# ---------------------------------------------------------------- S-25: rollback


REPOSITORY_BASELINE = "7.2.1"  # Manual §29.7's "currently 7.2.1", for the refuted reading only


def subject_rollback(cut_over_from, current, fields: dict, reading: str = "settled") -> str:
    """A subject's rollback at its admission (§19.1: "any other at its admission"). ``cut_over_from``: the source
    mode of the cutover that started the current NATIVE tenure, or None when no cutover did (a NATIVE genesis)."""

    form = record_form(fields)
    if form != "OK":
        return form
    if fields["from"] != current:
        return "REF_TARGET"                            # the record names the modes it moves between
    target = fields["to"]
    if reading == "settled":
        if cut_over_from is None or cut_over_from.get("mode") != "LEGACY" or cut_over_from != target:
            return "ENACTMENT_ROLLBACK"                # "back to LEGACY(p)": the pre-cutover process resumes
    elif reading == "repository_baseline":
        if target["protocol"] != REPOSITORY_BASELINE:
            return "ENACTMENT_ROLLBACK"
    return "ADMIT"                                     # any_legacy: the form alone


def unit_rollback(destination_mode, fields: dict) -> str:
    """A unit leaving a NATIVE subject for a LEGACY(p) subject, checked at the carrier's integration (§19.1)."""

    form = record_form(fields)
    if form != "OK":
        return form
    return "ADMIT" if fields["to"] == destination_mode else "REF_TARGET"


# ---------------------------------------------------------------- S-26: condition 6


def cutover_record_admission(actor: str, designated: frozenset | None, acceptance_eligible: frozenset,
                             carrier_integrated: bool = False, already_in_enactment: bool = False,
                             reading: str = "settled") -> str:
    """Catalogue §19.5: "the actor policy designates records the cutover MODE_TRANSITION directly"; admitted only
    while the enactment has no admitted integration and only once per enactment. ``designated``: the domain's
    ``cutover_holders``, None when absent."""

    if not actor.startswith("human:"):
        return "REFUSED"
    if designated is None:
        if reading != "acceptance_branch" or actor not in acceptance_eligible:
            return "REFUSED"                           # B9-G6: no designation, no cutover (SD-194's pattern)
    elif actor not in designated:
        return "REFUSED"
    if carrier_integrated or already_in_enactment:
        return "REFUSED"
    return "OK"


def frame_obligations(domain: str, item_gates: tuple, record_acts: bool, reading: str = "settled") -> frozenset:
    """The native obligations on ``s`` derived in the carrier's frame (catalogue §19.5, §7.5, §10.2)."""

    if not record_acts:
        return frozenset()                             # s is still LEGACY or UNGOVERNED in the frame
    out = {"ACCEPT(s)"} | {f"GATE({g})" for g in item_gates}
    if domain in ("D1", "D2"):
        out.add("REVIEW(s,r)")
    if reading == "separate_gate":
        out.add("GATE(cutover)")
    return frozenset(out)


def cutover_integration(conditions: dict, record_enactment: str | None, enactment: str, gate_decision: bool = False,
                        reading: str = "settled") -> str:
    """The carrier's integrating admission. ``conditions``: 1-5 as booleans. Condition 6 is the record acting in this
    enactment's frames (settled), or that and a gate decision (separate_gate). A failing condition is a non-merit
    wait (B9-G11): the candidate stays pending (``on_merits`` ends it instead)."""

    six = record_enactment == enactment and (gate_decision or reading != "separate_gate")
    if all(conditions.get(k, False) for k in (1, 2, 3, 4, 5)) and six:
        return "ENACT"
    return "NEW_ITERATION" if reading == "on_merits" else "PENDING"


# ---------------------------------------------------------------- S-27: condition 2

COVERING = frozenset({"MIGRATION", "EDITORIAL", "REPRESENTATION"})


def _path(unit: str, start, end, equivalences, classes, vetoed) -> bool:
    """§4.4: a path of passing hops of covering classes, each in its recorded direction, none vetoed."""

    frontier, seen = [start], {start}
    while frontier:
        r = frontier.pop()
        if r == end:
            return True
        for (u, a, b, cls) in equivalences:
            if u == unit and a == r and cls in classes and (u, a, b) not in vetoed and b not in seen:
                seen.add(b)
                frontier.append(b)
    return False


def condition_2(units, before: dict, after: dict, equivalences=frozenset(), vetoed=frozenset(),
                carrier: str = "MIGRATE", reading: str = "settled") -> bool:
    """Condition 2 on ``s`` (or, for a unit's cutover, on the moved unit alone): ``before`` is the pre-cutover
    revision of each unit (by S-16, the carrier's base for its own units), ``after`` the native one (``X``'s)."""

    changed = [u for u in units if before[u] != after[u]]
    if reading == "authoring_route" and carrier == "AUTHOR":
        return True                                    # C57's alternative: the AUTHOR route is the governed change
    if reading == "needs_equivalence_on_unchanged" and not changed:
        return any(e[0] in units for e in equivalences)
    classes = {"MIGRATION"} if reading == "strict_class" else COVERING
    if reading == "whole_subject":
        return not changed or any(_path(u, before[u], after[u], equivalences, classes, vetoed) for u in changed)
    return all(_path(u, before[u], after[u], equivalences, classes, vetoed) for u in changed)


# ---------------------------------------------------------------- S-28: template 5 on an item-level review


def integrates(e: dict, integration: str) -> bool:
    """``REVIEW(X)`` discharged by a passing review (engine.py ``review_codes``). Option A adds: some passing review of
    ``X`` records the uncertainty the result states in the integrating state, a re-review included."""

    if not e.get("integrates") or e.get("review") != "PASS":
        return False
    if integration == "option_a":
        return e.get("u_int") in _recorded(e)
    return True


def _recorded(e: dict) -> list:
    """What the passing reviews of ``X`` record: template 5 at each review's admission, against ``X``'s current
    result read in the frame at that head (legality.py ``memory_refusals``)."""

    out = [e.get("u_review")] if e.get("review") == "PASS" else []
    if e.get("rereview"):
        out.append(e.get("u_int"))
    return out


def carried(parts: dict, integration: str = "built", reading: str = "judged_only") -> list:
    """The uncertainties an item-level review must carry. ``parts``: part -> its enactments, in order; each
    enactment: ``u_first`` (the first result's uncertainty, when re-attested), ``u_review`` (the current result's
    at the review's head), ``review``, ``integrates`` (an integration is attempted), ``u_int`` (the current
    result's at the integrating head, or, unintegrated, at the head now), ``rereview``.

    ``judged_only`` (settled): the work the review judges, the latest integration of each part (catalogue §3.4's
    type-3 target), its current result (R46), unless a passing review of that transformation records it.
    ``as_built``: every enactment with a transformation, integrated or not (briefing.py:461-464). ``first_result``:
    as ``judged_only`` but read on the enactment's first result. ``review_guarantees``: SC-C9-1's hypothesis, the
    integrated uncertainty is the one the review saw."""

    out = []
    for part, enactments in parts.items():
        if reading == "as_built":
            chosen = enactments
        else:
            done = [e for e in enactments if integrates(e, integration)]
            chosen = done[-1:]
        for e in chosen:
            u = e.get("u_int")
            if reading == "first_result" and "u_first" in e:
                u = e["u_first"]
            if reading == "review_guarantees":
                u = e.get("u_review")
            if u is None or u in _recorded(e):
                continue
            if u not in out:
                out.append(u)
    return out


def at_most_one_on_every_history(integration: str, max_parts: int = 2) -> bool:
    """Every history of up to ``max_parts`` parts with one or two iterations each, every cause in {None, A, B} at the
    review and at the integration, every review outcome and re-review: the judged-only carried set has at most one
    member."""

    causes = [None, "A", "B"]
    one = [dict(u_review=r, review=o, integrates=True, u_int=i, rereview=rr)
           for r, o, i, rr in itertools.product(causes, ("PASS", "NO_PASS"), causes, (False, True))]
    for n in range(1, max_parts + 1):
        for histories in itertools.product(one, repeat=n):
            parts = {}
            for k, e in enumerate(histories):
                o = f"o{k}"
                parts[o] = [{**e, "u_review": e["u_review"] and (o, e["u_review"]),
                             "u_int": e["u_int"] and (o, e["u_int"])}]
            if len(carried(parts, integration)) > 1:
                return False
    return True


def carried_is_empty_on_every_history(integration: str = "option_a") -> bool:
    causes = [None, "A", "B"]
    for r, o, i, rr in itertools.product(causes, ("PASS", "NO_PASS"), causes, (False, True)):
        e = dict(u_review=r and ("o", r), review=o, integrates=True, u_int=i and ("o", i), rereview=rr)
        if carried({"p": [e]}, integration):
            return False
    return True
