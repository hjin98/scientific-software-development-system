"""Gate-lift plan Stage S round, batch 1: intake (Manual §18; catalogue §10.2, §13.6, §18.3-§18.4).

Governing SSDP version: 7.2.1. Design evidence only (DS-001). Each function is the proposed settlement of one
item of the gate-lift plan's §3 (workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md), beside the readings it was
weighed against. The production code never imports this module.

* S-1, realignment (SC-G1, SD-113). After an enacted ``ABSORB`` of delta ``(a, k)`` whose adverse disposition
  the owner upholds, a ``COORDINATE`` decision is owed by the standing plan's principal (the human where there is
  none), keyed ``(REALIGN, (a, k))``, with outcomes ``AMEND`` (an ordinary item restoring ``v0``, the value of
  ``Σ[k]`` before the adoption, in both ``Σ[k]`` and the declaration: a ``REPAIR`` item, an ``AUTHOR`` item for a
  D1-D3 unit, or for a cross-domain, kind or domain key a human change, Manual §13.2), ``CHALLENGE`` or
  ``ESCALATE``. It exists only while the upholding stands and the adopting admission is still the last admission
  (authored or adopted) that set ``Σ[k]``; the restoring admission ends it, and a later foreign delta on ``k`` is
  its own intake object. The pattern is Manual §16.11 (e)'s reverse-impact decision; no kind or holder is added.
  An answer does not end the duty (P2 attempt 2, GB1): the route waits on the answer's own work (an AMEND's plan
  change and restoring item, a CHALLENGE's adjudication), and when that work ends without ending the duty the
  chain's next decision is owed, keyed on the answer it follows; an ESCALATE puts the next one to a human.
* S-2, a foreign change's disposition (SD-115). Target ``{absorption}``: an absorption entry that moved the
  observed tree and for which ``INTAKE`` was derived. Minimum basis: an ``identity`` entry on that target. A
  ``QUARANTINE`` names only paths the change changed or added. Only a human is independent of it (its authors
  are unknown), so an ``ABSORB`` by anyone else is admitted but does not stand. A superseding disposition names
  the same target.
* S-2b, a quarantined key a candidate sets to the foreign value. For ``k`` in ``Q_n``, the candidate is an echo iff
  ``k`` is in ``Δ_Σ(X)`` (``decl(C)[k]`` differs from ``decl(B)[k]``) and the merged value equals the observed
  ``decl(T_n)[k]``, which differs from ``Σ_n[k]``: exactly where ``Σ_n ⊕ Δ_Σ(X)`` differs from ``Σ_{n+1}``. An echo
  is refused ``STRUCT_REVALIDATE``; rebased onto ``T_n`` the key is untouched and carries the quarantine; only an
  ``ABSORB`` adopts it (§18.5). A candidate that leaves ``k`` untouched carries it; one merging to ``Σ_n[k]``
  realigns; a both-sides change is a merge conflict (§7.2).
* S-3, ``INTAKE``'s two steps (SD-116; GR17, GR18). The investigator step ``INTAKE(o, investigate)`` is derived
  while the intake object exists and is discharged once a classification bearing on ``o``, admitted at or after
  ``o``'s position, stands, or a disposition of ``o`` stands. Such a classification derives the disposition step
  ``INTAKE(o, dispose)``, held by a human, ready at once, discharged when a disposition of ``o`` stands. A delta
  whose run no absorption began (F-e) can be neither classified nor disposed: its investigator step waits with
  human attention.
* S-24, an integration's uncovered paths (C39, batch 9; SD-221). Only an absorption is an intake object of the
  observed kind: an ``ABSORPTION``, not a fence, that moves the tree and changes, adds or removes a governed path is
  a foreign change, its uncovered paths flagged (GR14, GR2). An ``ADMISSION`` entry is never one, whatever paths its
  change gives ``ssds.unclassified``: intake is over content not produced by an admitted request (Manual §18.1), and
  an item writes unowned content through its write scope (§1.8). SD-190's option, replaced by SD-221, is the
  refuted reading ``admission_entry``.
"""

from __future__ import annotations

# ---------------------------------------------------------------- S-1 realignment


def realign(h: dict, reading: str = "settled"):
    """h: enacted, upheld (the owner's standing adverse disposition superseding the vetoed ABSORB), vetoed,
    v0 (Σ[k] before the adoption), last_setter ("adoption": the adopting admission is still the last admission
    that set Σ[k]; "authored", "restored" or "adopted_later" otherwise), answers (the admitted
    COORDINATION_DECISIONs, in admission order, each {id, to: the key it names, outcome, state}).

    The route is one chain (the register's post-answer rule for item routes, applied to this duty): the first
    decision is keyed (REALIGN, delta); each later one (REALIGN, delta, id of the answer it follows). A decision is
    answered by the first admitted decision naming its key (§15.5). Then the route waits on that answer's own work:
    an AMEND while its plan change is pending (state "pending") and while the restoring item it adds is open
    ("open"); a CHALLENGE while its adjudication is pending ("pending"). When that work ends without ending the
    duty (an AMEND's item closed unrestored, "closed"; a CHALLENGE dismissed, "dismissed"), the chain's next
    decision is owed; so is it after an AMEND whose plan change adds no restoring item ("no_item"). An ESCALATE
    answers the decision, and from then on every decision of the chain is held for an authenticated human (the
    register's held-decision pattern): only an answer by a human counts for a held decision.
    The duty itself ends only as before: the upholding relieved (an upheld CHALLENGE relieves it), or an admission
    other than the adoption setting Σ[k].

    Returns None (no duty), the decision owed ({kind: COORDINATE, key, holder, ...}) or the route's wait
    ({kind: WAIT, key: the answered decision, on: AMEND, ITEM or CHALLENGE}). Readings: ``any_decision`` lets any
    decision answer the key (P2 attempt 1, M01); ``answered_once`` (revision 3, P2 attempt 2 GB1) ends routing at
    the first answer; ``redispatch`` re-derives the next decision as soon as one is answered, ignoring the
    answer's pending work; ``escalate_ends`` lets an ESCALATE end the route; ``hold_once`` returns the chain to
    the principal after a held decision's answer fails; ``any_answerer`` lets an agent answer a held decision."""
    trigger = h["vetoed"] if reading == "on_veto" else h["upheld"]
    if not (h["enacted"] and trigger):
        return None
    if reading == "met_at_once":  # the catalogue's literal "decl(T)[k] = Σ[k]", true right after the ABSORB
        return None
    if h["last_setter"] != "adoption" and reading != "restore_always":
        return None
    key = ("REALIGN", h["delta"])
    holder = "principal"
    answers = list(h.get("answers", ()))
    while True:
        owed = {"kind": "COORDINATE", "key": key, "holder": holder, "restore": h["v0"],
                "outcomes": ("AMEND", "CHALLENGE", "ESCALATE"), "answered": False}
        ans = next((a for a in answers if (reading == "any_decision" or a["to"] == key)
                    and (holder != "human" or a.get("human") or reading == "any_answerer")), None)
        if ans is None:
            return owed
        answers.remove(ans)
        if reading == "answered_once":
            return {**owed, "answered": True}
        nxt = ("REALIGN", h["delta"], ans["id"])
        if ans["outcome"] == "ESCALATE":
            if reading == "escalate_ends":
                return {**owed, "answered": True}
            key, holder = nxt, "human"
            continue
        wait = {("AMEND", "pending"): "AMEND", ("AMEND", "open"): "ITEM",
                ("CHALLENGE", "pending"): "CHALLENGE"}.get((ans["outcome"], ans["state"]))
        if wait is not None and reading != "redispatch":
            return {"kind": "WAIT", "key": key, "on": wait}
        key = nxt
        if reading == "hold_once":
            holder = "principal"


def _realign_case(**kw):
    base = {"enacted": True, "upheld": True, "vetoed": True, "v0": "A", "last_setter": "adoption",
            "delta": ("abs1", ("u", "scope"))}
    base.update(kw)
    return base


# ---------------------------------------------------------------- S-2 the {absorption} target


def foreign_disposition(state: dict, rec: dict, reading: str = "settled") -> str:
    """state: changes: absorption -> {intake: bool, changed, added, removed}. rec: target {absorption},
    outcome, paths, basis (list of identity targets). Returns "ADMIT" or a refusal."""
    a = rec["target"].get("absorption")
    if set(rec["target"]) != {"absorption"}:
        return "REF_TARGET"
    ch = state["changes"].get(a)
    if ch is None or not ch["intake"]:
        return "REF_TARGET"
    if {"absorption": a} not in rec["basis"]:
        return "BASIS_MINIMUM"
    if rec["outcome"] == "QUARANTINE":
        allowed = ch["changed"] | ch["added"]
        if reading == "removed_paths_too":
            allowed = allowed | ch["removed"]
        if not rec.get("paths") or not set(rec["paths"]) <= allowed:
            return "REF_PATHS"
    elif rec.get("paths"):
        return "REF_PATHS"
    for old in rec.get("supersedes", ()):
        if old["target"] != rec["target"] and reading != "any_target_supersedes":
            return "REF_SUPERSEDES"
    return "ADMIT"


def stands(rec: dict, reading: str = "settled") -> bool:
    """A foreign change's disposition: adverse counts by existence (§5.10 (d)); an ABSORB needs independence,
    which only an attested human has for content of unknown authorship."""
    if rec["outcome"] != "ABSORB":
        return True
    if reading == "agent_independent":
        return rec["actor_class"] in ("HUMAN", "AGENT")
    return rec["actor_class"] == "HUMAN" and rec.get("attested", False)


# ---------------------------------------------------------------- S-2b a quarantined key echoed by a candidate


def classify_key(sigma, base, observed, cand, reading: str = "settled") -> str:
    """For a key k in Q_n (decl(T_n)[k] = observed differs from Σ_n[k] = sigma), with the request's facts: the
    candidate's base decl(B)[k], the candidate decl(C)[k], and the merge M of §7.2 (declaration keys conflict
    when changed differently on both sides). k is in Δ_Σ(X) iff decl(C)[k] differs from decl(B)[k]."""
    assert observed != sigma
    authored = cand != base
    if base == observed:
        merged = cand
    elif cand == base:
        merged = observed
    elif cand == observed:
        merged = observed
    else:
        return "CONFLICT"  # changed differently on both sides: no frame (§7.2)
    if merged == sigma:
        return "REALIGNS"
    if merged == observed:
        if authored and reading != "echo_is_authoring":
            return "STRUCT_REVALIDATE"  # an echo: Σ_n ⊕ Δ_Σ(X) differs from Σ_{n+1}
        return "AUTHORED" if authored else "CARRIES"
    return "STRUCT_REVALIDATE"


# ---------------------------------------------------------------- S-3 INTAKE's two steps


def intake_steps(obj: dict, classifications, dispositions, result=None, reading: str = "settled"):
    """obj: {exists, position}. classifications: [{position, standing}] bearing on obj. dispositions:
    [{stands}] of obj. result: the investigator's TASK_RESULT outcome, if any. Returns {step: obligation}."""
    if not obj["exists"]:
        return {}
    if not obj.get("answerable", True):  # a delta whose run no absorption began (F-e): nothing can answer it
        return {"investigate": {"holder": "investigator", "discharged": False, "waits": "HUMAN_ATTENTION"}}
    if reading == "any_position":
        moved = any(c["standing"] for c in classifications)
    else:
        moved = any(c["standing"] and c["position"] >= obj["position"] for c in classifications)
    if reading == "result_moves":
        moved = result is not None
    disposed = any(d["stands"] for d in dispositions)
    steps = {"investigate": {"holder": "investigator", "discharged": moved or disposed}}
    if moved:
        steps["dispose"] = {"holder": "human", "ready": True, "discharged": disposed}
    return steps


def summary(steps: dict):
    """A comparable digest: each derived step with its discharge (and its wait, where it waits)."""
    return tuple(sorted((k, v["holder"], v["discharged"]) + ((v["waits"],) if "waits" in v else ())
                        for k, v in steps.items()))


# ---------------------------------------------------------------- S-24 which entries are intake objects (SD-221)


def intake_object(entry: dict, reading: str = "settled"):
    """entry: {kind: ABSORPTION or ADMISSION, fence, moves (the observed head moves the tree), accepted, effect
    (C_n differs from B_n), changed_or_added, removed (governed paths), uncovered (those of changed_or_added that
    ssds.unclassified owns)}. Returns None or (object kind, its flagged uncovered paths)."""
    if entry["kind"] == "ABSORPTION":
        if entry.get("fence") or not entry["moves"] or not (entry["changed_or_added"] or entry["removed"]):
            return None
        return ("change", tuple(sorted(entry["uncovered"])))
    if entry["kind"] == "ADMISSION" and reading == "admission_entry" and entry.get("accepted") \
            and entry.get("effect") and entry["uncovered"]:
        return ("admission", tuple(sorted(entry["uncovered"])))
    return None
