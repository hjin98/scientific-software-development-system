"""Manual amendment A12 (proposed, revision 2): the adoption a pending candidate proposes, enacted by a standing
human ``ABSORB`` at that candidate's integration (SD-161, stakeholder decision record item 107).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). The production code never imports this module.
run_models.py runs its cases with the Stage S round's, as design evidence for a proposal: they bind nothing until
A12 is accepted.

Each function is the rule the proposal's text states (proposal §4), reduced to the facts the cases vary. A
``reading`` argument other than ``"settled"`` selects a reading the cases refute or compare (``refutes`` in the case
module):

* the record (proposal §4.1-§4.2). An ``ABSORB`` of a quarantined delta that a fixed transformation ``X``'s ``A``
  names may declare frame ``id(X)``. It is a frame record (Manual §7.5): it acts only in the frames of ``X``'s
  enactment and, once that enactment integrates, in the admitted state (Manual §5.2). So it enacts nothing at its
  own admission, and Admission refuses one whose delta ``X``'s ``A`` does not name or that is no longer its key's
  current delta. An ``ABSORB`` declaring the admitted frame keeps today's meaning: the records-only adoption,
  enacting at its admission. An agent's or unattested human's is admitted and stands for nothing (S-2);
* the enactment condition (§4.3). An integration of ``X`` with ``A`` non-empty adopts each delta of ``A`` only while
  that delta is still its key's current delta (S-8's rebase rule, read at the integration), an independent
  ``ABSORB`` of it acting in ``X``'s enactment's frame stands (only an attested human is independent of a delta,
  whose authors are unknown: F-b, SD-115, SD-117), and no adverse disposition of it stands, by anyone, in any frame
  (Manual §5.10 (d)). A promotion the adoption makes also needs its prospective acceptance (§7.6). Otherwise the
  integration is refused: a stale delta with S-8's ``REF_TRANSFORMATION``, any other failure with the enactment code
  (the model's ``ENACTMENT_ADOPTION``). Neither is a merit code (F35, kept by the integration design's I6), so a
  request refused with either leaves ``X`` pending. The Dispatcher waits while the condition can still hold (the
  delta current, and no adverse disposition standing in ``X``'s frame unless a vetoed ``ABSORB`` there awaits
  adjudication). Once it can no longer hold, derivation ends ``X`` (the design's I1 end 7, adoption lost): the
  candidate is a new iteration and no integration is submitted (revision 1, B1; revision 2, the design's I11
  alignment 2);
* the rebase (§4.6; the design's I5, C18, SD-164): at a moved head the integration is of the rebase ``X'_H`` in
  ``X``'s enactment (merge branch), or of ``X`` itself (empty branch). A frame ``ABSORB`` declaring ``id(X)`` acts in
  every frame of that enactment (Manual §5.2), and S-8 keeps ``A' = A`` only while each delta is current (I11
  alignment 1). A rebase is written ``"X'@H"``; its enactment is ``"X"``;
* contrary dispositions (§4.4): before the integration, a standing adverse disposition vetoes the ``ABSORB`` and
  nothing has enacted, so an upholding owes no realignment; relief is an upheld challenge, or an independent
  superseding ``ABSORB`` declaring frame ``id(X)``, which ends the adverse disposition only where it acts (revision 1,
  B2); after the integration, the rule for an enacted ``ABSORB`` applies unchanged (catalogue §18.4, S-1);
* S-2b (§4.8 (5)): for a key ``A`` names, the adoption branch decides: a merged value equal to the element's value
  is the adoption, any other (``Σ``'s included) ``STRUCT_REVALIDATE``, and the echo rule does not apply; for any
  other key S-2b is unchanged;
* R32 (§4.6): a result's ``A`` with no ``ABSORB`` is admitted, as built, and adopts nothing.

Refuted readings:
* ``enact_at_admission``: catalogue §18.4 as accepted, applied to a frame ``ABSORB``;
* ``no_absorb``: ``A`` alone adopts at the integration;
* ``any_actor``: an agent's or unattested human's ``ABSORB`` counts;
* ``any_enactment``: an ``ABSORB`` of another enactment's frame counts;
* ``pending_discharges``: the frame ``ABSORB`` discharges the delta's ``INTAKE`` in the admitted state before the
  integration;
* ``realign_pending``: an upholding before the integration owes a realignment;
* ``wait_always``: the Dispatcher waits even when the condition can no longer hold;
* ``submit_when_lost``: revision 1's route: once the condition can no longer hold the Dispatcher submits, relying on
  the refusal to route the new iteration; under F35 that refusal leaves ``X`` pending, stranded;
* ``refusal_ends``: every refused integration of a pending candidate ends it (revision 1's reading of Manual §10.4),
  against F35's merit codes as built and kept (the design's I6);
* ``rebase_new_enactment``: a rebase ``X'`` is an enactment of its own, so a frame-``X`` ``ABSORB`` does not act in it;
* ``veto_after_enactment_only``: catalogue §18.4's "Contrary dispositions" read as concerning only an enacted
  ``ABSORB``, so a pending one is not vetoed;
* ``accepted``: S-14's texts before A12.

Compared readings, not refuted (the proposal's open decisions or its own choices):
* ``echo_first``: S-2b's echo refused even for a key ``A`` names (decision 3 (b));
* ``submit_on_review``: the Dispatcher submits once review and conformance hold;
* ``literal_pending``: every ``ABSORB`` of a delta a pending ``A`` names enacts nothing, the admitted-frame one
  refused (decision 2 (b));
* ``merit_codes``: the adoption condition's refusals made merit codes, so the Dispatcher submits a request it knows
  Admission must refuse and the refusal ends ``X`` (the design's I11 weighed it and did not take it; decision 9 (c)).
"""

from __future__ import annotations

ADMITTED = "ADMITTED"
ADVERSE = {"RECONCILE", "SPLIT", "ARCHIVE", "RETAIN_AS_EVIDENCE", "MARK_GENERATED", "QUARANTINE", "REJECT",
           "DISPOSABLE"}  # Manual §5.10 (a): every INTAKE_DISPOSITION other than ABSORB
# F35 (Phase F plan; kept by the integration design's I6): the reasons that judge the candidate itself
MERIT_PREFIXES = ("STRUCT_", "RELATION_", "CYCLE_")
MERIT_CODES = {"CONFORMANCE_FAILED", "AUTH_WRITE_SCOPE", "AUTH_PROTECTED", "STALE_RETAINED", "OBLIGATION_REENACTED",
               "REGRESSION"}


def absorb(actor: str = "ATTESTED_HUMAN", frame: str = ADMITTED, delta=("abs1", ("u", "scope")), **kw) -> dict:
    return {"outcome": "ABSORB", "actor": actor, "frame": frame, "delta": delta, **kw}


def adverse(outcome: str = "REJECT", actor: str = "AGENT", frame: str = ADMITTED, delta=("abs1", ("u", "scope")),
            **kw) -> dict:
    assert outcome in ADVERSE
    return {"outcome": outcome, "actor": actor, "frame": frame, "delta": delta, **kw}


def independent(d: dict) -> bool:
    """A delta's authors are unknown, so only an authenticated human presenting its non-authorship attestation is
    independent of it (Manual §5.10 (f); F-b, SD-115, SD-117)."""
    return d["actor"] == "ATTESTED_HUMAN"


def stands(d: dict, reading: str = "settled") -> bool:
    """An adverse disposition stands by existence until ended (§5.10 (d), (e)); an ABSORB only when independent."""
    if d.get("superseded"):
        return False
    if d["outcome"] != "ABSORB":
        return True
    return reading == "any_actor" or independent(d)


def enactment_of(t: str) -> str:
    """Manual §5.2: an enactment is a task's transformation with its clean machinery rebases. A rebase ``X'_H`` is
    written ``"X'@H"`` and is in ``X``'s enactment (the integration design's I5: always rebased from ``X``)."""
    return t.split("'")[0]


def acts(d: dict, enactment: str | None, integrated=frozenset(), reading: str = "settled") -> bool:
    """Manual §5.2: a record acts in a state iff it declares the admitted frame, or the frame of an enactment that has
    integrated, or the frame of the state's own enactment. ``enactment`` is the state's transformation (None: the
    admitted state); a record declaring id(X) acts in the frame of X's rebase X'_H too (I11)."""
    if d["frame"] == ADMITTED or d["frame"] in integrated:
        return True
    if enactment is None:
        return False
    if reading == "rebase_new_enactment":
        return d["frame"] == enactment
    return enactment_of(d["frame"]) == enactment_of(enactment)


def stands_in(d: dict, dispositions, enactment: str | None, integrated=frozenset(), reading: str = "settled") -> bool:
    """d stands in a state: it stands (``superseded`` marks an ending that acts everywhere: an upheld challenge, or an
    admitted-frame superseder), and no independent superseder of it (``supersedes`` = its id) acts in that state.
    A superseder declaring frame id(X) ends d only where it acts (catalogue §7.5): in X's frames, and in the admitted
    state once X integrates (proposal §4.4, B2)."""
    if not stands(d, reading):
        return False
    return not any(x.get("supersedes") == d.get("id") and d.get("id") is not None and stands(x)
                   and acts(x, enactment, integrated) for x in dispositions)


# ---------------------------------------------------------------- the record (§4.1-§4.2)


def admit_absorb(d: dict, fixed: dict, dispositions=(), pending_a=frozenset(), current=None,
                 reading: str = "settled") -> str:
    """Admission of an ABSORB. fixed: enactment id -> the deltas its fixed transformation's A names. dispositions:
    the admitted dispositions. current: key -> its current delta's absorption (None: not checked). pending_a: deltas
    some pending candidate's A names (``literal_pending`` only). An adverse disposition the ABSORB itself supersedes
    does not count against it (proposal §4.4, the relief route, B2)."""
    if any(x["delta"] == d["delta"] and x["outcome"] != "ABSORB" and stands(x)
           and not (x.get("id") is not None and d.get("supersedes") == x["id"]) for x in dispositions):
        return "REF_ADVERSE"  # catalogue §18.4: an ABSORB of a delta under a standing adverse disposition
    if d["frame"] == ADMITTED:
        if reading == "literal_pending" and d["delta"] in pending_a:
            return "REF_PENDING"
        return "ADMIT"
    if d["frame"] not in fixed:
        return "REF_TRANSFORMATION"  # the declared frame names no fixed transformation (step 2)
    if d["delta"] not in fixed[d["frame"]]:
        return "REF_TARGET"  # a frame ABSORB adopts only a delta its transformation's A names
    if current is not None and current.get(d["delta"][1]) != d["delta"][0]:
        return "REF_TARGET"  # ... that is still its key's current delta (note 7)
    return "ADMIT"  # an agent's or unattested human's is admitted and stands for nothing (S-2)


def enacts_at_admission(d: dict, reading: str = "settled") -> bool:
    """Whether an admitted ABSORB changes Σ at its own admission: the records-only path does; a frame ABSORB never
    does (it does not act in the admitted state, §5.2)."""
    if not stands(d):
        return False
    return d["frame"] == ADMITTED or reading == "enact_at_admission"


# ---------------------------------------------------------------- the enactment condition (§4.3)


def adoption_condition(enactment: str, a, dispositions, current: dict, reading: str = "settled") -> str:
    """For each delta (absorption, key) of A: still its key's current delta (S-8), no adverse disposition of it
    standing (any frame, any actor), and an independent ABSORB of it acting in the enactment's frame standing."""
    for delta in a:
        absorption, key = delta
        if current.get(key) != absorption:
            return "REF_TRANSFORMATION"  # S-8: no longer its key's current delta
        on = [d for d in dispositions if d["delta"] == delta]
        if reading == "enact_at_admission" and any(d["outcome"] == "ABSORB" and stands(d) for d in on):
            return "REF_TRANSFORMATION"  # the ABSORB enacted at its admission: the key left the quarantine
        adv = [d for d in on if d["outcome"] != "ABSORB" and stands_in(d, dispositions, enactment)]
        if adv and reading != "veto_after_enactment_only":
            return "ENACTMENT_ADOPTION"  # vetoed (§5.10 (d)): an adverse disposition objects in every state
        if reading == "no_absorb":
            continue
        frame_ok = (lambda d: True) if reading == "any_enactment" else (lambda d: acts(d, enactment, reading=reading))
        if not any(d["outcome"] == "ABSORB" and stands_in(d, dispositions, enactment, reading=reading) and frame_ok(d)
                   for d in on):
            return "ENACTMENT_ADOPTION"
    return "HOLDS"


def integration(enactment: str, a, dispositions, current: dict, promotes: bool = False,
                prospective: bool = False, reading: str = "settled") -> str:
    """The integrating admission of Y, X itself or its rebase X'_H (Manual §7.6, §8.3 step 4; I5, I11): ADOPT, or a
    refusal code."""
    c = adoption_condition(enactment, a, dispositions, current, reading)
    if c != "HOLDS":
        return c
    if promotes and not prospective:
        return "ENACTMENT_MISSING"  # §7.6: a promotion carries a prospective acceptance that counts
    return "ADOPT" if a else "INTEGRATE"


def merit(code: str) -> bool:
    """F35: a REJECT names X, ending it, only when every reason judges the candidate itself."""
    return code.startswith(MERIT_PREFIXES) or code in MERIT_CODES


def route_after_refusal(code: str, reading: str = "settled") -> str:
    """What a submitted integrating request's outcome does to X: integrated; a merit refusal ends it, a new iteration
    (Manual §10.4, F35); any other refusal leaves it PENDING (F35, the design's I6), the adoption condition's included
    (revision 2). ``merit_codes`` makes those merit codes; ``refusal_ends`` ends X on every refusal."""
    if code in ("ADOPT", "INTEGRATE"):
        return "INTEGRATED"
    if (merit(code) or reading == "refusal_ends"
            or (reading == "merit_codes" and code in ("REF_TRANSFORMATION", "ENACTMENT_ADOPTION"))):
        return "NEW_ITERATION"
    return "PENDING"


def can_still_hold(enactment: str, a, dispositions, current: dict) -> bool:
    """The adoption condition can still come to hold for X only where, for every delta of A, the delta is current and
    either no adverse disposition of it stands in X's frame (an ABSORB may still be recorded) or an independent ABSORB
    of it stands there, vetoed, so that the disagreement is derived in X's frame and can be adjudicated (§5.10 (g))."""
    for delta in a:
        if current.get(delta[1]) != delta[0]:
            return False
        on = [d for d in dispositions if d["delta"] == delta]
        vetoed = any(d["outcome"] != "ABSORB" and stands_in(d, dispositions, enactment) for d in on)
        absorbed = any(d["outcome"] == "ABSORB" and stands_in(d, dispositions, enactment) and acts(d, enactment)
                       for d in on)
        if vetoed and not absorbed:
            return False
    return True


def adoption_lost(enactment: str, a, dispositions, current: dict) -> bool:
    """The integration design's I1 end 7, derivation's latch (once A12 is accepted): a delta of A is no longer its
    key's current delta, or the adoption condition can no longer come to hold (proposal §3.1 point 8). The design
    latches end 7 over admitted history; the model evaluates it in one state, which its cases need."""
    return bool(a) and not can_still_hold(enactment, a, dispositions, current)


def dispatcher(enactment: str, a, dispositions, current: dict, review_and_conformance: bool = True,
               reading: str = "settled") -> str:
    """Catalogue §11.5 (3) as amended (B1; revision 2): with review and conformance holding, the Dispatcher submits
    once the adoption condition holds; it waits while the condition can still come to hold, shown on the delta's
    intake step or the frame's adjudication; once it can no longer hold, derivation has ended the candidate (I1 end
    7) and nothing is submitted: NEW_ITERATION. A submitted request's outcome routes as F35 says
    (``route_after_refusal``); REFUSED_NEW_ITERATION marks a new iteration reached by submitting a refused request."""
    if not review_and_conformance:
        return "WAIT"
    route = (lambda: route_after_refusal(integration(enactment, a, dispositions, current), reading))
    if reading == "submit_on_review" or adoption_condition(enactment, a, dispositions, current) == "HOLDS":
        r = route()
        return "REFUSED_NEW_ITERATION" if r == "NEW_ITERATION" else r
    if adoption_lost(enactment, a, dispositions, current) and reading != "wait_always":
        if reading in ("submit_when_lost", "merit_codes"):
            r = route()  # revision 1's route: submit, and let the refusal route the candidate
            return "REFUSED_NEW_ITERATION" if r == "NEW_ITERATION" else r
        return "NEW_ITERATION"  # ended in derivation; no integration is submitted
    return "WAIT_ADOPTION"


def sigma_after(history, fixed: dict, current: dict, reading: str = "settled") -> tuple:
    """Σ over a history of events ("dispose", d) and ("integrate", enactment), from Σ[key] = "v0" for every key
    quarantined with observed value "v1". fixed: enactment id -> its A. Returns (Σ, the outcome of each event)."""
    sigma = {k: "v0" for k in current}
    current, dispositions, log, integrated = dict(current), [], [], set()
    for ev in history:
        if ev[0] == "dispose":
            d = ev[1]
            pending_a = {x for e, a in fixed.items() if e not in integrated for x in a}
            code = (admit_absorb(d, fixed, dispositions, pending_a, current, reading) if d["outcome"] == "ABSORB"
                    else "ADMIT")
            log.append(code)
            if code != "ADMIT":
                continue
            dispositions.append(d)
            key = d["delta"][1]
            if d["outcome"] == "ABSORB" and enacts_at_admission(d, reading) and current.get(key) == d["delta"][0]:
                sigma[key] = "v1"  # adopted at this admission: the key leaves the quarantine
                current.pop(key)
        else:
            code = integration(ev[1], fixed[ev[1]], dispositions, current, reading=reading)
            log.append(code)
            if code in ("ADOPT", "INTEGRATE"):
                integrated.add(ev[1])
                for _, key in fixed[ev[1]]:
                    sigma[key] = "v1"
                    current.pop(key)
    return sigma, tuple(log)


# ---------------------------------------------------------------- the admitted state while pending (§4.2)


def intake_admitted(dispositions, integrated=frozenset(), pending=frozenset(), reading: str = "settled") -> tuple:
    """The delta's INTAKE in the admitted state: discharged when a disposition stands there (SD-116), which reads
    only acting records (§5.2). A frame ABSORB of a pending enactment does not act there: the INTAKE stays open and
    its human step shows the pending candidate."""
    shown = tuple(sorted(pending))  # B1: every pending candidate whose A names the delta, shown on the step
    for d in dispositions:
        if not stands_in(d, dispositions, None, integrated):
            continue
        if acts(d, None, integrated) or (reading == "pending_discharges" and d["outcome"] == "ABSORB"):
            return ("DISCHARGED", shown)
    return ("OPEN", shown)


# ---------------------------------------------------------------- contrary dispositions (§4.4)


def realignment_owed(adopting_admission_happened: bool, upheld: bool, later_setter: bool = False,
                     reading: str = "settled") -> bool:
    """S-1: a realignment decision exists only while the upholding stands and the adopting admission is still the
    last admission that set Σ[k]. Before the integration nothing was adopted, so none is owed."""
    if reading == "realign_pending":
        return upheld
    return adopting_admission_happened and upheld and not later_setter


def disagreement_route(delta_has_unit_owner: bool, integrated: bool) -> tuple:
    """A standing adverse disposition vetoing an acting ABSORB derives the owner's adjudication in the states where
    the ABSORB acts (§5.10 (g)): before the integration, X's frame, as REVIEW(X) is derived there; after it, the
    admitted state. A delta with no owner (a new unit, the governed/ignore key) waits with human attention
    (SD-117)."""
    where = "ADMITTED_STATE" if integrated else "FRAME_X"
    return (where, "ADJUDICATE_OWNER" if delta_has_unit_owner else "HUMAN_ATTENTION")


def after_integration(adverse_later: bool) -> tuple:
    """After the adopting integration, a later standing adverse disposition vetoes the ABSORB's support but does not
    undo the enactment (catalogue §18.4): Σ keeps the adopted value."""
    return ("v1", "VETOED" if adverse_later else "SUPPORTS")


# ---------------------------------------------------------------- S-2b and step 4 (a) (§4.5)


def classify_key(sigma, base, observed, cand, named_in_a: bool = False, reading: str = "settled") -> str:
    """Step 4 (a) for a key k in Q_n (decl(T_n)[k] = observed ≠ Σ_n[k] = sigma), with S-2b's echo rule. For a key
    A names, a merged value equal to the observed (the delta's) value is the adoption, whatever the base; its
    authority is the enactment condition, checked separately."""
    assert observed != sigma
    authored = cand != base
    if base == observed:
        merged = cand
    elif cand == base or cand == observed:
        merged = observed
    else:
        return "CONFLICT"  # §7.2: a declaration key changed differently on both sides
    if named_in_a and not (authored and merged == observed and reading == "echo_first"):
        # B3: for a key A names the adoption branch decides; a merged value other than the element's is refused
        return "ADOPTS" if merged == observed else "STRUCT_REVALIDATE"
    if merged == sigma:
        return "REALIGNS"
    if merged == observed:
        if authored:
            return "STRUCT_REVALIDATE"  # S-2b: an echo
        return "CARRIES"
    return "STRUCT_REVALIDATE"  # another value authored over the key (R32: an adopted value not the delta's)


# ---------------------------------------------------------------- R32 (§4.6)


def result_admission(a, current: dict, dispositions) -> tuple:
    """L3's R32 as built: a TASK_RESULT whose A names current deltas with no adverse disposition standing is
    admitted with no ABSORB; it changes no Σ (F42). Returns (code, Σ changed)."""
    keys = [k for _, k in a]
    if len(keys) != len(set(keys)):
        return ("REF_ADOPTION", False)
    for absorption, key in a:
        if current.get(key) != absorption:
            return ("REF_ADOPTION", False)
        if any(d["delta"] == (absorption, key) and d["outcome"] != "ABSORB" and stands(d) for d in dispositions):
            return ("REF_ADOPTION", False)
    return ("ADMIT", False)


# ---------------------------------------------------------------- S-14's placements under A12


def s14_placement(placement: str, reading: str = "settled") -> str:
    """S-14's enumeration (cases_gl_l4) with A12's placement added. ``accepted``: the texts before A12, under which
    a frame ABSORB is outside §7.5's closed list."""
    d = ("abs1", ("u", "scope"))
    cur = {("u", "scope"): "abs1"}
    if reading == "accepted":
        from rebase_gl import adopting_integration
        return "OUTSIDE_7_5" if placement == "human_absorb_in_frame" else adopting_integration(placement)
    if placement == "human_absorb_first":
        # a records-only ABSORB still enacts at its admission, so A is no longer current at the integration
        return "REF_TRANSFORMATION"
    if placement == "agent_absorb_with_result":
        return "NOT_STANDING" if reading == "accepted" else integration("X", [d], [absorb("AGENT", "X")], cur)
    if placement == "absorb_with_integration":
        return "NO_NEW_JUDGMENT"  # catalogue §11.5 (3), unchanged
    if placement == "no_absorb":
        return "NO_AUTHORITY" if reading == "accepted" else integration("X", [d], [], cur)
    if placement == "human_absorb_in_frame":
        return "OUTSIDE_7_5" if reading == "accepted" else integration("X", [d], [absorb("ATTESTED_HUMAN", "X")], cur)
    raise ValueError(placement)


S14_PLACEMENTS = ("human_absorb_first", "agent_absorb_with_result", "absorb_with_integration", "no_absorb",
                  "human_absorb_in_frame")
