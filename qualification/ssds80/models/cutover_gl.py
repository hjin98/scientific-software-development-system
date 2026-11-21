"""Gate-lift plan Stage S round, batch 10 (L9f): the cutover and rollback forms (S-25 to S-28).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module, and this
module imports nothing from production code.

Case labels (run_models.py): ``settled`` is what owner text decides, or, since G2 workplan revision 10 bound, what
SD-227 to SD-232 decided; ``provisional`` is settled on baseline text but open under SERIOUS CHALLENGE SC-L9T1-1
(SD-226). The reading named ``proposed`` below is the batch's recommended branch of each choice (C53, C55, C57, C58),
which the stakeholder took; its name is kept. Every other computed, unrefuted reading is an alternative the
stakeholder did not select.

* S-25, the cutover and rollback record (Manual §19.1, §19.5, §19.7, §0.4 B1-B3, §29.7, §31.1 G4; catalogue §7.4,
  §19.5; A11 §4.6, §4.11; register S-5 units row; R157). The proposed shared form for every record with ``NATIVE``
  on one side: ``{subject|unit, from, to, quiescence}`` into ``NATIVE`` and ``{subject|unit, from, to, baseline}``
  out of it. Whose baseline a subject resumes is C53 (c): ``proposed`` reads the subject's own pre-cutover
  ``LEGACY(p)``; ``repository_baseline`` (§0.4 B3, §29.7) and ``any_legacy`` are its alternatives.
* S-26, condition 6 (C55): ``proposed`` reads the designated human's signed cutover ``MODE_TRANSITION`` as the
  decision; ``separate_gate`` is the alternative, a Manual question if chosen.
* S-27, condition 2 (C57): ``proposed`` is the literal reading, one current ``MIGRATION``-class equivalence on the
  subject itself from its pre-cutover revision to its native one; ``per_part``, ``covering_classes`` and
  ``authoring_route`` are the alternatives.
* S-28 and SC-L9f-1 (C58): at `1b4f00de` an integration admits a route-1 uncertainty whose cause drifted after its
  passing review, which no judgment accepted (confirmed by probe through the real Admission). ``option_a``
  (proposed) adopts SD-225's interim: integrate when no current uncertainty is stated or a passing review records it;
  otherwise an item's candidate waits with ``REVALIDATE(review)`` and a principal's ``CONTRACT`` candidate ends ("4
  review lost"). Route 2 and C7 are not modelled.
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
    """Over every admitted history of three modes, the two readings give the same frame. This holds by construction
    (the member's admission check forces ``from`` to the held mode), so it is a definitional remark, not evidence:
    the choice between them is representational."""

    modes = [L("7.2.1"), L("7.1.0"), U]
    for rec_from, at_rec, at_int in itertools.product(modes, repeat=3):
        if record_admission_source(rec_from, at_rec, "member") != "OK":
            continue
        if frame_exists(rec_from, at_rec, at_int, "member") != frame_exists(rec_from, at_rec, at_int, "held"):
            return False
    return True


# ---------------------------------------------------------------- S-25: rollback


REPOSITORY_BASELINE = "7.2.1"  # Manual §29.7's "currently 7.2.1" (with §0.4 B3): C53 (c)'s alternative


def subject_rollback(cut_over_from, current, fields: dict, reading: str = "proposed") -> str:
    """A subject's rollback at its admission (§19.1: "any other at its admission"). ``cut_over_from``: the source
    mode of the cutover that started the current NATIVE tenure, or None when no cutover did (a NATIVE genesis)."""

    form = record_form(fields)
    if form != "OK":
        return form
    if fields["from"] != current:
        return "REF_TARGET"                            # the record names the modes it moves between
    target = fields["to"]
    if reading == "proposed":
        if cut_over_from is None or cut_over_from.get("mode") != "LEGACY" or cut_over_from != target:
            return "ENACTMENT_ROLLBACK"                # "back to LEGACY(p)": the pre-cutover process resumes
    elif reading == "repository_baseline":
        if cut_over_from is not None and cut_over_from.get("mode") != "LEGACY":
            return "ENACTMENT_ROLLBACK"                # §19.1: an UNGOVERNED subject cut over has none
        if target["protocol"] != REPOSITORY_BASELINE:
            return "ENACTMENT_ROLLBACK"
    return "ADMIT"                                     # any_legacy: the form alone


def unit_origin(history) -> dict | None:
    """The unit's mode before the cutover that began its current NATIVE stay. ``history``: the cutovers that made the
    unit NATIVE, in order, each ``(kind, from_mode)`` with kind "unit_cutover" (its own record) or "subject_cutover"
    (its subject's, since parts share their subject's mode, §19.1, M3). The last cutover gives the origin (the check
    of a8055110, A-B1). An earlier stay can have ended without the unit's own rollback: a unit cut over from
    UNGOVERNED into a NATIVE subject that was cut over from LEGACY(p) leaves NATIVE when that subject rolls back.
    Whether §19.1's "no way back" bars that subject rollback is open in the Manual and goes with SC-L9T1-1 (SD-226);
    the model does not decide it. None: no cutover made it NATIVE (a NATIVE-at-genesis unit)."""

    return history[-1][1] if history else None


def unit_origin_guard(entered_from) -> str | None:
    """§19.1: "a unit that entered NATIVE from UNGOVERNED has no way back" (§32.2: it "inherits the subject-level
    gap"), whether it entered by its own cutover or its subject's. ``entered_from``: ``unit_origin``'s value. A
    NATIVE-at-genesis unit (None) is not barred by any text: §19.1 lets a unit leaving NATIVE go to any LEGACY(p)
    subject, and C53 (c) concerns subjects only."""

    return "ENACTMENT_ROLLBACK" if entered_from == U else None


def unit_rollback(destination_mode, fields: dict, history=()) -> str:
    """A unit leaving a NATIVE subject for a LEGACY(p) subject, checked at the carrier's integration (§19.1): into any
    LEGACY(p) subject unless it entered NATIVE from UNGOVERNED (``unit_origin`` and ``unit_origin_guard``, composed
    here)."""

    form = record_form(fields)
    if form != "OK":
        return form
    origin = unit_origin_guard(unit_origin(history))
    if origin is not None:
        return origin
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
    """§4.4: a path of passing hops of the given classes, each in its recorded direction, none vetoed."""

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


def condition_2(subject: str, parts: tuple, before: dict, after: dict, equivalences=frozenset(), vetoed=frozenset(),
                carrier: str = "MIGRATE", reading: str = "proposed") -> bool:
    """Condition 2 for ``subject`` (for a unit's cutover, ``subject`` is the moved unit and ``parts`` is empty).
    ``before``/``after``: each unit's pre-cutover and native revision (``X``'s; by S-16 the base for its own units).

    ``proposed`` (literal): one current, unvetoed equivalence of class ``MIGRATION`` on the subject itself, from its
    pre-cutover revision to its native one (Manual §19.5 (2), catalogue §19.5 (2)); an unchanged revision needs none,
    C57 (d)'s proposed and unaccepted choice (no owner text settles it; §4.4's ``sat`` is about a content basis entry).
    ``needs_equivalence_on_unchanged``: C57 (d)'s alternative, the same equivalence also for an unchanged revision,
    relating the equal revisions, with the class, veto and subject checks unchanged. ``per_part``: one on each
    changed part instead
    (A11's per-unit pattern, stated for status). ``covering_classes``: §4.4 paths of ``MIGRATION``, ``EDITORIAL`` or
    ``REPRESENTATION`` hops. ``authoring_route``: an ``AUTHOR`` carrier's own governance is the separately governed
    change."""

    if reading == "authoring_route" and carrier == "AUTHOR":
        return True
    targets = [p for p in parts if before[p] != after[p]] if reading == "per_part" else \
        ([subject] if before[subject] != after[subject] else [])
    if reading == "needs_equivalence_on_unchanged" and not targets:
        # C57 (d)'s alternative changes only the exemption: the subject's own current, unvetoed MIGRATION equivalence,
        # relating its unchanged revisions (Codex's recheck of c49cbce5, R1)
        return any(q == (subject, before[subject], after[subject], "MIGRATION") and q[:3] not in vetoed
                   for q in equivalences)
    classes = COVERING if reading == "covering_classes" else {"MIGRATION"}
    if reading == "covering_classes":
        return all(_path(u, before[u], after[u], equivalences, classes, vetoed) for u in targets)
    return all(any(q == (u, before[u], after[u], "MIGRATION") and q[:3] not in vetoed for q in equivalences)
               for u in targets)


# ---------------------------------------------------------------- S-28: template 5 on an item-level review


def integrates(e: dict, integration: str) -> bool:
    """``REVIEW(X)`` discharged by a passing review (engine.py ``review_codes``). Option A adds: some passing review of
    ``X`` records the uncertainty the result states in the integrating state, a re-review included."""

    if not e.get("integrates") or e.get("review") != "PASS":
        return False
    if integration == "option_a":
        # SD-225's predicate: true when the result states no current route-1 uncertainty (workflow.py
        # review_records_uncertainty); otherwise some passing review must record it
        return e.get("u_int") is None or e.get("u_int") in _recorded(e)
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
    """Every history of up to ``max_parts`` parts with ONE enactment each, every cause in {None, A, B} at the review
    and at the integration, every review outcome, with and without a re-review: whether the judged-only carried set
    has at most one member. Under ``option_a`` the result is a tautology of ``integrates`` and ``carried`` sharing
    ``_recorded``: it shows what the rule claims, not independent evidence."""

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
    """One part, one enactment, the same enumeration: the carried set is empty. A tautology under ``option_a``
    (above)."""

    causes = [None, "A", "B"]
    for r, o, i, rr in itertools.product(causes, ("PASS", "NO_PASS"), causes, (False, True)):
        e = dict(u_review=r and ("o", r), review=o, integrates=True, u_int=i and ("o", i), rereview=rr)
        if carried({"p": [e]}, integration):
            return False
    return True


def integration_outcome(e: dict, integration: str = "built") -> tuple:
    """SC-L9f-1's drift path for one unpartitioned item (the check's probe): the integration's outcome and the route-1
    uncertainties it carries that no passing review of ``X`` recorded. ``built``: ``review_codes`` reads discharge
    and judged content only, so it integrates. ``option_a``: it waits (non-merit, ``X`` pending) until a passing
    review records the uncertainty in the integrating state."""

    if not e.get("integrates") or e.get("review") != "PASS":
        return ("PENDING", [])
    if not integrates(e, integration):
        return ("PENDING", [])
    u = e.get("u_int")
    return ("INTEGRATE", [] if u is None or u in _recorded(e) else [u])


def interim_lifecycle(e: dict, holder: str) -> tuple:
    """SD-225's built interim, both branches (the l9b repair's item 5), for a route-1 candidate whose passing reviews
    do not record its current uncertainty. ``holder``: "item" (an item's candidate) or "CONTRACT" (a principal's,
    whose every passing review is then lost, since none records it). Route 2 and C7 are outside this model. The
    outcome names states only; it proves no derivation, dispatch or issuability (as ``rereview=True`` proves none).
    Domain: a candidate with a passing review. With none, neither branch applies (``REVALIDATE(review)`` needs a stale
    passing review, and ``items.py`` ends ``X`` only when there are reviews and all are lost): it stays pending.
    Whether the reviews still qualify is read from the uncertainties, not from whether an integration is attempted
    (``integrates``): a qualifying candidate not yet integrating stays pending with no route, and an unqualified one
    takes its branch before any attempt, as the real owners derive it (Codex's recheck of c49cbce5, R2)."""

    if e.get("review") != "PASS":
        return ("PENDING", None)
    if e.get("u_int") is None or e.get("u_int") in _recorded(e):
        return ("INTEGRATE", None) if e.get("integrates") else ("PENDING", None)
    if holder == "item":
        return ("PENDING", "REVALIDATE(review)")
    if holder == "CONTRACT":
        return ("ENDED: 4 review lost", "CONTRACT ready")   # no REVALIDATE(review) for a principal (§10.3)
    raise ValueError(holder)
