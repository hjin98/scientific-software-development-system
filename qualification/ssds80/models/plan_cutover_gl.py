"""Stage S batch 14 (S-39 to S-41): a plan's mode-only cutover (SD-260), F1 and F2.

Governing SSDP 7.2.1. Design evidence only (DS-001); every expectation was written from the
batch-14 draft before execution, never a production oracle. No production code is imported.

Labels since G2 workplan revision 13 bound (rows S-39 to S-41, decided by SD-260 and SD-273 and
accepted by SD-276 and SD-277, stakeholder record item 147): the cases the accepted rows decide are
``settled``: every S-39 and S-41 case, and C77 option B's S-40 cases. ``proposed`` stays on:
options A, C and D's cases (diagnostics of the unchosen options), and option B's ``agent_class``
case, whose positive value needs an agent to be issued the derived ACCEPT, which only the
holder-class default (HUMAN when the list names no agent class, else REVIEWER) gives; that default
is still proposed (G2 revision 13, flagged; SD-273 names no holder class). The design reading the
rules compute is still named "proposed" inside the functions; only the case labels changed.

What it discriminates: which write-set entries a carrier's own acting PLAN cutover record excuses
from the write-scope checks (Admission step 3 and the conformance BOUNDARY/candidate-end reading of
the same predicate); that the write set itself keeps the mode effect; the negatives SD-260 names
(content, declaration, membership, a second plan, a non-cutover carrier, a fenced or overtaken
carrier, earlier rulesets); condition 3 for a plan under each C77 option; F2's membership refusal.
For the fenced case it refuses an actual write, never the absent exception alone ('fence_refuses').

What it cannot: real Admission order, signatures, lifecycle windows (7a-R3), frame existence,
conditions 1, 2, 4-6 (taken as explicit inputs), replay, publication, or any product consumer.
Primitive facts (acting, admitted, independent, covered) are explicit fixture inputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

from cases_s5_1 import S5Case

CUTOVER_SYSTEM = "/4"
EFFECTS = frozenset({"content", "declaration", "semantic", "region", "membership", "role", "scope", "kind", "mode"})
STAGED_KINDS = frozenset({"EVIDENCE_SPEC", "EVIDENCE_RECORD", "GENERATED"})   # 7a-R8 staging retained (7b-i build)


@dataclass(frozen=True)
class W:
    """One effect-keyed write-set entry (catalogue §1.2): the unit, its subject in Y, that subject's kind."""
    unit: str
    subject: str
    kind: str
    effects: frozenset


@dataclass(frozen=True)
class Rec:
    """An admitted subject-cutover MODE_TRANSITION (7a-R3) as the frame owner reports it."""
    subject: str
    kind: str = "PLAN"
    enactment: str = "e1"
    transformation: str = "X"
    admitted: bool = True        # passed 7a-R3 at its own lifecycle admission
    acting: bool = True          # frame.cutovers[subject] is this record in Y's frame
    to: str = "NATIVE"


@dataclass(frozen=True)
class Req:
    """A carrier's integrating request, reduced to the facts the write-scope step reads."""
    write_set: tuple
    records: tuple = ()
    system: str = CUTOVER_SYSTEM
    enactment: str = "e1"
    y: str = "X"                 # the transformation integrated (a clean rebase Y of X keeps the enactment)
    enactment_integrated: bool = False   # this enactment already integrated (fenced re-application path)
    frame_exists: bool = True    # False when another carrier cut the subject over first (overtaken, §7.4)
    scope: frozenset = frozenset()
    principal_plan: str | None = None    # R118: a principal-bound integration writes its own plan
    evidence_specs: frozenset = frozenset()
    missing: frozenset = frozenset()     # cutover conditions 1-6 missing, from 7b-i's query
    agent_protected: bool = False
    reapplication: bool = False  # a re-application enactment after an earlier enactment's integration was fenced


def w(unit, subject=None, kind="PLAN", *effects):
    return W(unit, subject or unit, kind, frozenset(effects or ("mode",)))


PLAN_UNITS = (w("plan.work"), w("plan.work.objective", "plan.work"), w("plan.work.item", "plan.work"))
REC = Rec("plan.work")


def _acting(req: Req, rec: Rec, reading: str) -> bool:
    if reading == "record_anywhere":
        return rec.admitted
    if not (rec.admitted and rec.acting and not req.enactment_integrated):
        return False
    if reading == "by_transformation":
        return rec.transformation == req.y
    return rec.enactment == req.enactment


def exempt(req: Req, e: W, reading: str = "proposed") -> bool:
    """SD-260: a unit of the record's own PLAN subject whose only difference is the enacted mode."""
    if reading == "literal":
        return False
    if reading != "all_systems" and req.system != CUTOVER_SYSTEM:
        return False
    recs = [r for r in req.records if r.kind == "PLAN" and r.to == "NATIVE" and _acting(req, r, reading)]
    if reading == "any_plan_unit":
        return e.kind == "PLAN" and bool(recs)
    return e.kind == "PLAN" and e.effects == frozenset({"mode"}) and any(r.subject == e.subject for r in recs)


def effective_write_set(req: Req, reading: str = "proposed") -> tuple:
    """The one §1.2 set, which every trigger reads; a mode-dropping reading is a D4 bypass."""
    if reading == "drop_mode":
        return tuple(replace(e, effects=e.effects - {"mode"}) for e in req.write_set if e.effects - {"mode"})
    return req.write_set


def scope_violations(req: Req, reading: str = "proposed") -> tuple:
    out = []
    for e in effective_write_set(req, reading):
        if exempt(req, e, reading):
            continue
        if req.principal_plan is not None and e.subject == req.principal_plan:
            continue                                     # R118/I12: a principal's own plan, unchanged
        if e.kind == "PLAN" or e.unit not in req.scope:
            out.append(e.unit)
        elif e.kind == "EVIDENCE_SPEC" and e.unit not in req.evidence_specs:
            out.append(e.unit)
    return tuple(out)


def candidate_end(req: Req, reading: str = "proposed"):
    """Conformance BOUNDARY (§14.3) reads the same predicate: '5 out of scope' ends the pending candidate."""
    return "5 out of scope" if scope_violations(req, reading) else None


def decide(req: Req, reading: str = "proposed"):
    """(decision, codes, mode effects) for the step-3/7b-i terms modelled here."""
    if not req.frame_exists:
        return ("REJECT", ("NO_FRAME",), ())               # exact code stays the frame owner's (7a-R2, §7.4)
    act = reading if reading in ("record_anywhere", "by_transformation") else "proposed"
    acting = [r for r in req.records if _acting(req, r, act)]
    if any(r.kind in STAGED_KINDS for r in acting):
        return ("REJECT", ("SCHEMA_UNSUPPORTED",), ())
    codes = set()
    if scope_violations(req, reading):
        codes |= {"AUTH_WRITE_SCOPE", "CONFORMANCE_FAILED"}
    if reading == "fence_refuses" and req.reapplication and not acting:
        # Wrong reading (review C3-B1): the absent exception treated as a write-scope failure, with no write.
        codes |= {"AUTH_WRITE_SCOPE", "CONFORMANCE_FAILED"}
    if req.agent_protected:
        codes.add("AUTH_PROTECTED")
    if acting and req.missing:
        codes.add("ENACTMENT_CUTOVER")
    if codes:
        return ("REJECT", tuple(sorted(codes)), ())
    return ("ACCEPT", (), tuple(sorted((r.subject, "NATIVE") for r in acting)))


def lint(scope, kinds) -> tuple:
    """§13.2: the contract's scope names no plan unit, whatever the exception (unchanged)."""
    return tuple(sorted(u for u in scope if kinds.get(u) == "PLAN"))


# ---- F1: condition 3 for a PLAN subject under C77's options -------------------------------------------

@dataclass(frozen=True)
class C3:
    acceptors: frozenset | None = None          # [domains.plan] acceptors; None = key absent
    acceptance: str | None = None               # actor of a prospective ACCEPTANCE PASS on the exact triple
    acceptance_class: str = "HUMAN"
    plan_acceptance: bool = False               # prospective PLAN_ACCEPTANCE ACCEPTED, whole target in the frame
    plan_acceptance_independent: bool = True    # §11.2/§5.10 (f): not the principal's or carrier's lineage
    independent: bool = True                    # §5.10 (f) for the ACCEPTANCE
    earlier_tenure: bool = False                # SD-254: used in an earlier native tenure of this carrier
    covered: bool = True                        # a current plan acceptance covers every item now (head)


def condition3(c: C3, option: str):
    """(holds, obligation derived in the carrying frame)."""
    designated = c.acceptors is not None and (c.acceptance in c.acceptors
                                               or f"class:{c.acceptance_class}" in c.acceptors)
    acc_ok = c.acceptance is not None and c.independent and not c.earlier_tenure
    if option == "built":                        # today: Support.qualified, an absent list qualifies anyone
        return (acc_ok and (c.acceptors is None or designated), None)
    if option == "A":
        ok = c.plan_acceptance and c.plan_acceptance_independent and not c.earlier_tenure
        return (ok, None if ok else "PLAN_ACCEPT")
    if option == "B":
        ok = acc_ok and designated
        return (ok, None if ok else ("ACCEPT" if c.acceptors else "ACCEPT waiting: no designated plan acceptor"))
    if option == "C":
        return (acc_ok and designated and c.acceptance_class == "HUMAN", None)
    if option == "D":
        return (c.covered, None)
    raise ValueError(option)


# ---- cases ---------------------------------------------------------------------------------------------

CASES: list = []
WRONG = ("literal", "drop_mode", "any_plan_unit", "record_anywhere", "all_systems", "by_transformation",
         "fence_refuses")


def case(name, why, expected, fn, *refutes):
    """An S-39 or S-41 case: decided by G2 revision 13's accepted rows 1 and 3, so ``settled``."""
    CASES.append(S5Case("pc_" + name, why, expected,
                        {"settled": lambda: fn("proposed"), **{r: (lambda r=r: fn(r)) for r in WRONG}},
                        {r: why for r in refutes}))


def plan_req(**k):
    return Req(write_set=PLAN_UNITS, records=(REC,), **k)


ACC = ("ACCEPT", (), (("plan.work", "NATIVE"),))
REF = ("REJECT", ("AUTH_WRITE_SCOPE", "CONFORMANCE_FAILED"), ())

# positives
case("p1_mode_only_empty_scope", "SD-260: the plan's own units change mode only under its acting record",
     ACC, lambda r: decide(plan_req(), r), "literal")
case("p1_candidate_not_ended", "the conformance/candidate-end reading uses the same predicate (probe: '5 out of scope')",
     None, lambda r: candidate_end(plan_req(), r), "literal")
case("p1_write_set_keeps_mode", "§1.2's one set still lists the plan units; only the scope reading excuses them",
     ("plan.work", "plan.work.item", "plan.work.objective"),
     lambda r: tuple(sorted(e.unit for e in effective_write_set(plan_req(), r))), "drop_mode")
case("p2_residual_part", "every own part, the residual included, is the subject's (§1.4, M3)",
     ACC, lambda r: decide(Req((*PLAN_UNITS, w("plan.work.~", "plan.work")), (REC,)), r), "literal")
case("p3_carrier_in_standing_plan", "a MIGRATE item of another plan naming plan.work; that plan is not written",
     ACC, lambda r: decide(plan_req(), r), "literal")
case("p4_clean_rebase", "Y rebases X: the record acts through the same enactment (7b-i-R2/R4)",
     ACC, lambda r: decide(plan_req(y="Y"), r), "literal", "by_transformation")
TWO = Req((*PLAN_UNITS, w("plan.b")), (REC, Rec("plan.b")))
case("p5_two_plans_two_records", "each plan's units under its own record; all-or-none (T21's pattern)",
     ("ACCEPT", (), (("plan.b", "NATIVE"), ("plan.work", "NATIVE"))), lambda r: decide(TWO, r), "literal")
case("p6_with_d4_content_in_scope", "an ordinary in-scope D4 write beside the plan's mode effect",
     ACC, lambda r: decide(Req((*PLAN_UNITS, w("s1", None, "D4", "content")), (REC,), scope=frozenset({"s1"})), r),
     "literal")
# the exception does not waive conditions or other checks
case("n_conditions_missing", "the exception removes only the scope refusal; condition 3 missing is ENACTMENT_CUTOVER",
     ("REJECT", ("ENACTMENT_CUTOVER",), ()), lambda r: decide(plan_req(missing=frozenset({3})), r), "literal")
case("n_protected", "AUTH_PROTECTED unaffected (§25.3)", ("REJECT", ("AUTH_PROTECTED",), ()),
     lambda r: decide(plan_req(agent_protected=True), r), "literal")
# SD-260's named negatives
for eff in ("content", "declaration", "semantic", "region", "membership", "role", "scope", "kind"):
    case(f"n_{eff}_of_objective", f"SD-260: a {eff} change to a plan unit stays refused",
         REF, lambda r, eff=eff: decide(Req((w("plan.work"), w("plan.work.objective", "plan.work", "PLAN", "mode", eff),
                                             w("plan.work.item", "plan.work")), (REC,)), r), "any_plan_unit")
case("n_content_without_mode", "a content-only plan unit in the same carrier stays refused",
     REF, lambda r: decide(Req((*PLAN_UNITS, w("plan.work.note", "plan.work", "PLAN", "content")), (REC,)), r),
     "any_plan_unit")
case("n_second_plan_content", "a second plan written by content, no record of its own",
     REF, lambda r: decide(Req((*PLAN_UNITS, w("plan.b", None, "PLAN", "content")), (REC,)), r), "any_plan_unit")
case("n_second_plan_mode_no_record", "a second plan's mode effect with no record of its own (unrealizable; guard)",
     REF, lambda r: decide(Req((*PLAN_UNITS, w("plan.b")), (REC,)), r), "any_plan_unit")
case("n_non_cutover_carrier", "an ordinary MIGRATE carrier with no record writing a plan unit (unchanged)",
     ("REJECT", ("AUTH_WRITE_SCOPE", "CONFORMANCE_FAILED"), ()),
     lambda r: decide(Req((w("plan.work.objective", "plan.work", "PLAN", "content"),)), r))
case("n_record_of_other_subject", "a D4 record in the carrier excuses no plan unit",
     REF, lambda r: decide(Req((w("s1", None, "D4"), w("plan.work.objective", "plan.work", "PLAN", "content")),
                               (Rec("s1", "D4"),), scope=frozenset({"s1"})), r))
case("n_record_other_enactment", "another enactment's pending record does not act in this frame",
     REF, lambda r: decide(Req(PLAN_UNITS, (Rec("plan.work", enactment="e0", transformation="X0", acting=False),)), r),
     "record_anywhere")
case("n_record_not_admitted", "a refused record (non-holder, wrong source, principal carrier) authorizes nothing",
     REF, lambda r: decide(Req(PLAN_UNITS, (replace(REC, admitted=False),)), r))
# N8, fenced re-application (review C3-B1): "e1's old record provides no authority" is kept apart from "an actual
# prohibited plan write is refused". Traced owner: Frame.write_set (derivation/frames.py) compares both trees with
# the admitted modes plus only this enactment's acting cutovers (cutover.records is keyed on the enactment and is
# empty once it integrated); outside_scope (derivation/writescope.py) checks only units in that set. After e1's
# integration is fenced, SD-252 keeps plan.work NATIVE, so an unchanged-tree e2 has no mode effect: its set is empty.
FENCED = dict(records=(REC,), enactment="e2", reapplication=True)   # e1's old, non-acting record supplied
for eff in ("content", "declaration", "membership"):
    case(f"n_fenced_reapplication_{eff}", f"N8: re-application e2 makes a {eff} write to plan.work.objective; "
         "e1's old record excuses nothing and the actual write is refused",
         REF, lambda r, eff=eff: decide(Req((w("plan.work.objective", "plan.work", "PLAN", eff),), **FENCED), r))
case("n_fenced_old_record_guard", "N8 guard, SYNTHETIC: a fresh mode effect is unrealizable for e2 after the fence; "
     "even supplied one, e1's old record acts for no later enactment",
     REF, lambda r: decide(Req(PLAN_UNITS, **FENCED), r), "record_anywhere", "by_transformation")
case("p_fenced_unchanged_tree_old_record", "N8 control: unchanged tree, NATIVE kept, empty write set; no scope "
     "refusal and no mode effect from e1's record (model terms only, not evidence that a whole e2 integrates)",
     ("ACCEPT", (), ()), lambda r: decide(Req((), **FENCED), r), "record_anywhere", "fence_refuses")
case("p_fenced_unchanged_tree_no_record", "N8 control without any record: no write, no scope refusal (model terms "
     "only, not evidence that a whole e2 integrates)",
     ("ACCEPT", (), ()), lambda r: decide(Req((), enactment="e2", reapplication=True), r), "fence_refuses")
case("n_integrated_enactment", "a record of an already integrated enactment authorizes no later write",
     REF, lambda r: decide(plan_req(enactment_integrated=True), r), "record_anywhere")
case("n_overtaken", "another carrier cut plan.work over first: this carrier has no frame (§7.4)",
     ("REJECT", ("NO_FRAME",), ()), lambda r: decide(plan_req(frame_exists=False), r))
for system in ("/1", "/2", "/3"):
    case(f"n_ruleset_{system[1]}_no_record", "no subject cutover record exists before /4: plan writes refused",
         REF, lambda r, s=system: decide(Req(PLAN_UNITS, (replace(REC, admitted=False),), system=s), r))
    case(f"n_ruleset_{system[1]}_guard", "the predicate is keyed on /4 even against a hypothetical record (guard)",
         REF, lambda r, s=system: decide(Req(PLAN_UNITS, (REC,), system=s), r), "all_systems")
case("n_d3_mode_only_empty_scope", "D1-D4 keep §1.2: a mode-only D3 carrier must name its subject",
     ("REJECT", ("AUTH_WRITE_SCOPE", "CONFORMANCE_FAILED"), ()),
     lambda r: decide(Req((w("s1", None, "D3"),), (Rec("s1", "D3"),)), r), "drop_mode")
case("p_d3_mode_only_named", "D3 with its subject in scope integrates (unchanged)",
     ("ACCEPT", (), (("s1", "NATIVE"),)),
     lambda r: decide(Req((w("s1", None, "D3"),), (Rec("s1", "D3"),), scope=frozenset({"s1"})), r))
case("n_staged_kind", "EVIDENCE_SPEC and other non-D1-D4 kinds stay staged; the exception is PLAN only",
     ("REJECT", ("SCHEMA_UNSUPPORTED",), ()),
     lambda r: decide(Req((w("ev", None, "EVIDENCE_SPEC"),), (Rec("ev", "EVIDENCE_SPEC"),)), r))
case("n_unnamed_evidence_spec", "an unnamed evidence specification stays refused beside a plan cutover",
     REF, lambda r: decide(Req((*PLAN_UNITS, w("spec", None, "EVIDENCE_SPEC", "content")), (REC,),
                               scope=frozenset({"spec"})), r))
case("p_principal_own_plan", "R118: a principal's own-plan write is unchanged and needs no record",
     ("ACCEPT", (), ()), lambda r: decide(Req((w("plan.work.objective", "plan.work", "PLAN", "content"),),
                                             principal_plan="plan.work"), r))
case("n_principal_other_plan", "a principal writing another plan stays refused",
     REF, lambda r: decide(Req((w("plan.b", None, "PLAN", "content"),), principal_plan="plan.work"), r))
case("n_lint_scope_names_plan", "§13.2 lint still refuses a contract scope naming a plan unit (the widened diagnostic)",
     ("plan.work",), lambda r: lint({"plan.work"}, {"plan.work": "PLAN"}))
# F2: a unit entering a NATIVE plan (7b-ii); S and T share a kind (7b-ii-R3), so S is a LEGACY plan
F2 = Req((w("p", "s2", "PLAN", "membership", "mode"), w("s1", None, "PLAN", "membership"),
          w("s2", None, "PLAN", "membership"), w("u", "s2", "PLAN", "membership")))
case("f2_unit_into_native_plan", "SD-260's membership clause: refused for every carrier (probe: p, s1, s2, u)",
     REF, lambda r: decide(F2, r))
case("f2_candidate_ends", "the carrier ends '5 out of scope' at its result (probe: position 4)",
     "5 out of scope", lambda r: candidate_end(F2, r))
case("f2_guard_membership", "even a (hypothetical) acting plan record cannot excuse a membership change",
     REF, lambda r: decide(replace(F2, records=(Rec("s2"),)), r), "any_plan_unit")


# F1: condition 3 under each C77 option (case names carry the option; each is that option's expected value)
#: option B's cases whose value rests on the holder-class default, which stays proposed (G2 revision 13, flagged)
HOLDER_DEFAULT = {"agent_class"}


def c3case(option, name, why, expected, c, *refutes):
    """Option B's cases are decided by SD-273 (C77 option B) and G2 revision 13's row 2, so ``settled``, except
    ``HOLDER_DEFAULT``; options A, C and D stay ``proposed`` as diagnostics."""
    label = "settled" if option == "B" and name not in HOLDER_DEFAULT else "proposed"
    CASES.append(S5Case(f"pc_c77{option}_{name}", why, expected,
                        {label: (lambda: condition3(c, option)), "built": (lambda: condition3(c, "built"))},
                        {r: why for r in refutes}))


H = "human:h"
c3case("A", "plan_acceptance", "A: a prospective independent PLAN_ACCEPTANCE meets it", (True, None),
       C3(plan_acceptance=True))
c3case("A", "acceptance_not_counted", "A: an ACCEPTANCE on the plan triple is not the plan's acceptance kind",
       (False, "PLAN_ACCEPT"), C3(acceptors=frozenset({H}), acceptance=H), "built")
c3case("A", "principal_lineage", "A: §11.2 excludes the plan's contract-author lineage", (False, "PLAN_ACCEPT"),
       C3(plan_acceptance=True, plan_acceptance_independent=False))
c3case("B", "designated", "B: an independent ACCEPTANCE by a designated plan acceptor", (True, None),
       C3(acceptors=frozenset({H}), acceptance=H))
c3case("B", "absent_list", "B: an absent [domains.plan] acceptors list designates no one (SD-256/SD-258 pattern)",
       (False, "ACCEPT waiting: no designated plan acceptor"), C3(acceptance=H), "built")
c3case("B", "undesignated_human", "B: a human outside the list does not count", (False, "ACCEPT"),
       C3(acceptors=frozenset({"human:other"}), acceptance=H), "built")
c3case("B", "agent_class", "B: an agent counts only if policy names its class (issued the derived ACCEPT only "
       "under the proposed holder-class default, REVIEWER when the list names a non-human class)", (True, None),
       C3(acceptors=frozenset({"class:AGENT"}), acceptance="agent:r", acceptance_class="AGENT"))
c3case("B", "earlier_tenure", "B: SD-254's exclusion applies unchanged", (False, "ACCEPT"),
       C3(acceptors=frozenset({H}), acceptance=H, earlier_tenure=True))
c3case("B", "not_independent", "B: §5.10 (f) independence from the plan's and carrier's authors", (False, "ACCEPT"),
       C3(acceptors=frozenset({H}), acceptance=H, independent=False))
c3case("C", "designated_human", "C: a hand-placed designated human ACCEPTANCE; nothing derived", (True, None),
       C3(acceptors=frozenset({H}), acceptance=H))
c3case("C", "absent_list", "C: absent list designates no one", (False, None), C3(acceptance=H), "built")
c3case("C", "agent_never", "C: no obligation is derived, so no agent can be issued it", (False, None),
       C3(acceptors=frozenset({"class:AGENT"}), acceptance="agent:r", acceptance_class="AGENT"), "built")
c3case("D", "covered", "D: the plan's current plan-acceptance coverage at the head meets it", (True, None),
       C3(covered=True))
c3case("D", "uncovered", "D: an uncovered item leaves it unmet", (False, None), C3(covered=False, acceptance=H),
       "built")
c3case("D", "reused_after_rollback", "D: coverage is not tenure-bound, so SD-254 has no bite (a disclosed cost)",
       (True, None), C3(covered=True, earlier_tenure=True))
