"""Conditional C42-C48 oracles, stated before execution; see round batch 8.

S5Case's `settled` convention means proposed, not accepted. Explicit per-kind
expectation rows are independent of attention_gl.allowed. No expected value is
computed by the candidate rules. Mutants are documentary alternative readings,
not production-code mutations or an empirical comparison of implementations.
"""
from dataclasses import replace

from cases_s5_1 import S5Case
from attention_gl import (Answer, Attention, Route, admit, allowed, counted, episode,
                          escalation, identity, intake, loss, request, resume, view)

CASES = []


def case(name, why, expected, fn, *refutes):
    CASES.append(S5Case(name, why, expected,
                        {r: lambda r=r: fn(r) for r in ("settled", *refutes)},
                        {r: why for r in refutes}))


# C42 table, all six outcomes. Literal expectations are from S-19, not allowed().
TABLE = {
    "report": (True, True, False, False, True, True),
    "question": (False, True, False, False, True, True),
    "escalation": (True, True, False, False, True, True),
    "no_judge": (True, True, False, False, True, False),
    "integrity": (True, True, False, False, True, True),
    "amendment": (True, True, False, False, True, True),
    "disagreement": (True, True, False, False, True, True),
    "delegate": (True, True, False, False, True, True),
    "fe": (True, True, False, False, True, False),
    "budget": (True, True, False, False, True, False),
    "offer_disagreement": (True, True, False, False, True, False),
}
TOKENS = ("ACKNOWLEDGE", "ANSWER", "ACCEPT", "REJECT", "REDIRECT", "MOOT")
for kind, expectations in TABLE.items():
    a = Attention(kind)
    for token, permitted in zip(TOKENS, expectations):
        r = Answer("h", (kind, "e1", 1) if kind in {"no_judge", "fe", "budget", "offer_disagreement"}
                   else (kind, "e1"), token,
                   content="answer-object" if token in {"ANSWER", "REDIRECT"} else None,
                   redirect="route" if token == "REDIRECT" else None)
        why = f"S-19/C42 {kind} {token}; redirect has an existing matching route (C46)"
        refutes = ("today_gate",) if permitted else ("any_outcome",)
        case(f"table_{kind}_{token.lower()}", why, "ADMIT" if permitted else "OBLIGATION_OUTCOME_INVALID",
             lambda reading, a=a, r=r: admit(a, r, routes=(Route("route", "e1"),), reading=reading), *refutes)

# Every row's mechanical effect is tested separately from its admission result.
REMEDIES = {"report": "COORDINATE", "question": "NONE", "escalation": "COORDINATE",
            "no_judge": "ELIGIBLE_JUDGE", "integrity": "INTEGRITY", "amendment": "PLAN_ACCEPT",
            "disagreement": "DISPOSITION", "delegate": "NONE", "fe": "ORIGIN_OR_END",
            "budget": "CLASSIFICATION_OR_BUDGET", "offer_disagreement": "DISPOSITION"}
for kind, remedy in REMEDIES.items():
    condition = kind in {"no_judge", "fe", "budget", "offer_disagreement"}
    a = Attention(kind, remedy=remedy)
    target = (kind, "e1", 1) if condition else (kind, "e1")
    r = Answer("h", target, "ANSWER" if kind == "question" else "ACKNOWLEDGE",
               content="answer-object" if kind == "question" else None)
    expected = (True, "WAITING", remedy, "h") if condition else (False, "CLOSED", remedy, "h")
    case(f"effect_{kind}", "S-19/S-21: attention never discharges the underlying work", expected,
         lambda reading, a=a, r=r: view(a, (r,), reading),
         *( ("permanent_close", "repeat_prompt", "answer_repairs") if condition
            else (("answer_repairs",) if remedy != "NONE" else ()) ))
    case(f"loss_{kind}", "§3.4/§15.2: retained source, pre-loss answer not in force",
         (True, "READY", remedy, None),
         lambda reading, a=a, r=r: view(a, loss((r,), 2), reading), "loss_keeps_answer")

A = Attention("report", remedy="COORDINATE")
H = Answer("h1", ("report", "e1"))
case("agent_cannot_answer", "A8 authenticated human only", "AUTH_ACTOR",
     lambda r: admit(A, replace(H, human=False), reading=r))
case("wrong_attention_target", "§3.4 typed target", "OBLIGATION_NOT_DERIVED",
     lambda r: admit(A, replace(H, target=("report", "other")), reading=r))
case("first_answer_counts", "C42: first in-force human response, no latest-wins substitution", "h1",
     lambda r: counted(A, (H, replace(H, id="h2", actor="human-b", position=3)), r).id, "last_wins")
case("second_answer_refused", "C42: an answered notification cannot receive an unrelated second response",
     "OBLIGATION_ANSWERED", lambda r: admit(A, replace(H, id="h2"), (H,), reading=r))
case("own_author_can_correct", "C42, §8.3 step 3: exact-target author supersession", "ADMIT",
     lambda r: admit(replace(A, present=False), replace(H, id="h2", supersedes="h1"), (H,), reading=r),
     "no_supersession")
case("other_human_cannot_supersede", "C42: no new owner/authority to replace another human", "AUTH_SUPERSEDES",
     lambda r: admit(A, replace(H, id="h2", actor="human-b", supersedes="h1"), (H,), reading=r),
     "foreign_supersession")
case("supersession_replacement_counts", "§15.2: superseded answer does not count", "h2",
     lambda r: counted(A, (replace(H, superseded=True), replace(H, id="h2", supersedes="h1", position=3)), r).id)
case("blocked_answer_reopens", "§15.2 resolving record must stay in force", (True, "READY", "COORDINATE", None),
     lambda r: view(A, (replace(H, blocked=True),), r))
case("revoked_answer_reopens", "§15.2 resolving record must stay in force", (True, "READY", "COORDINATE", None),
     lambda r: view(A, (replace(H, revoked=True),), r))
case("pending_frame_answer_cannot_close_head", "Manual §5.2 acting records", (True, "READY", "COORDINATE", None),
     lambda r: view(A, (replace(H, acting=False),), r), "nonacting_counts")
case("materiality_upgrade_keeps_answer", "C48: same event, changed display priority", "h1",
     lambda r: (counted(replace(A, materiality="CRITICAL"), (H,), r) or Answer("NONE", ())).id,
     "materiality_rekeys")
case("distinct_event_needs_answer", "§15.2 different report identity", (True, "READY", "COORDINATE", None),
     lambda r: view(replace(A, event="e2"), (H,), r))
case("adjudication_is_not_attention_answer", "PC-4/C44 separate typed answers", (True, "READY", "COORDINATE", None),
     lambda r: view(A, (), r, adjudicated=True), "adjudication_closes_all")
N = Attention("no_judge", remedy="ELIGIBLE_JUDGE")
NH = Answer("nh", ("no_judge", "e1", 1))
case("no_judge_ack_keeps_visible_wait", "PC-5/C45, Manual §5.10 (f)/(h)(4)",
     (True, "WAITING", "ELIGIBLE_JUDGE", "nh"), lambda r: view(N, (NH,), r), "permanent_close")
case("condition_no_repeat_answer", "C42/C45: acknowledged WAITING does not accept unbounded duplicates",
     "OBLIGATION_ANSWERED", lambda r: admit(N, replace(NH, id="n2"), (NH,), reading=r))
case("condition_ends", "§5.10: no attention when missing-judge condition no longer holds",
     (False, "ABSENT", "NONE", None), lambda r: view(replace(N, present=False, remedy="NONE"), (NH,), r))
case("condition_new_occurrence", "C48: end and return is not a persistent old wait", 4,
     lambda r: episode((True, True, False, True, True), r), "reuse_episode")
case("condition_continuous_occurrence", "C48: unrelated admissions do not create a new prompt", 1,
     lambda r: episode((True, True, True), r))
case("old_ack_does_not_answer_new_occurrence", "C48: event key includes condition onset",
     (True, "READY", "ELIGIBLE_JUDGE", None), lambda r: view(replace(N, onset=4), (NH,), r))

Q = Attention("question")
QH = Answer("q", ("question", "e1"), "ANSWER", content="answer-object")
case("answer_content_required", "C43/C-G6: ANSWER must recover actual human content", "SCHEMA_RECORD",
     lambda r: admit(Q, replace(QH, content=None), reading=r), "contentless_answer")
case("answer_object_must_be_retained", "C43: a digest is not evidence of presence", "REF_OBJECT",
     lambda r: admit(Q, QH, objects=frozenset(), reading=r))
case("ack_carries_no_content", "C43 closed outcome-dependent members", "SCHEMA_RECORD",
     lambda r: admit(A, replace(H, content="answer-object"), reading=r))
DH = replace(H, outcome="REDIRECT", content="answer-object", redirect="route")
for name, routes in (
    ("absent", ()), ("different_event", (Route("route", "e2"),)),
    ("consumed", (Route("route", "e1", derived=False),)),
    ("wrong_kind", (Route("route", "e1", kind="IMPLEMENT"),)),
    ("wrong_frame", (Route("route", "e1", acts_for_source=False),)),
):
    case(f"redirect_{name}_refused", "C46: no invented route or authority transfer", "REF_TARGET",
         lambda r, routes=routes: admit(A, DH, routes=routes, reading=r), "invent_redirect")
case("redirect_existing_adjudication", "C46: existing causally matching route", "ADMIT",
     lambda r: admit(A, DH, routes=(Route("route", "e1", kind="ADJUDICATE"),), reading=r))
case("redirect_does_not_answer_destination", "C46: reference only, existing route remains",
     (False, "CLOSED", "COORDINATE", "h1"), lambda r: view(A, (DH,), r), "answer_repairs")

for reverse in (False, True):
    records = (H, replace(H, id="h2", outcome="MOOT"))
    if reverse:
        records = tuple(reversed(records))
    case(f"same_request_duplicate_{reverse}", "R81 pattern/C42: request order never chooses outcome",
         "OBLIGATION_RESULT_DUPLICATE", lambda r, records=records: request((A,), records, reading=r), "record_order")
B = Attention("delegate", event="e2")
BH = Answer("b", ("delegate", "e2"))
case("merged_explicit_members", "§15.6/C47: one signed judgment lists every member", "ADMIT",
     lambda r: request((A, B), (H, BH), reading=r))
case("merged_invalid_member_refuses_batch", "C47: no silent partial HD merge", "AUTH_ACTOR",
     lambda r: request((A, B), (H, replace(BH, human=False)), reading=r))
case("unlisted_member_stays_open", "C47: no wildcard from displayed grouping", (True, "READY", "NONE", None),
     lambda r: view(B, (H,), r))
case("mixed_merge_no_ack_for_question", "C47 intersection of per-kind outcomes", "OBLIGATION_OUTCOME_INVALID",
     lambda r: request((A, Q), (H, replace(QH, outcome="ACKNOWLEDGE", content=None)), reading=r))

for origin in ("item", "item_held", "late_revert", "reapply"):
    case(f"escalation_{origin}", "SD-188/§15.5: item/recovery decision still owed",
         ("ATTENTION", True, origin == "item_held"),
         lambda r, origin=origin: escalation(origin, r, human_answer=True), "all_held", "human_answers_item")
case("escalation_realign", "SD-188/S-1: held successor, no duplicate notification", ("HELD", True, True),
     lambda r: escalation("realign", r), "all_attention")
for origin in ("report", "recurrence_template", "recurrence_family", "recurrence_revert",
               "recurrence_discrepancy", "refused_review", "pem_stale", "newer_external"):
    case(f"escalation_{origin}", "R92/S-7/S-10: once-answered event plus attention",
         ("ATTENTION", False, False), lambda r, origin=origin: escalation(origin, r, human_answer=True),
         "all_held", *(("advisory_reopens",) if origin == "newer_external" else ()))
case("pem_update_cannot_escalate", "S-10: only AMEND/DECLINE", ("REFUSED_OUTCOME", True, False),
     lambda r: escalation("pem_update", r))
case("question_answer_resumes", "C44/§15.3: sole required answer, new attempt eligible", True,
     lambda r: resume(frozenset({"question"}), frozenset({"question"}), reading=r))
case("attention_alone_does_not_resume_blocker", "C44: required coordination still missing", False,
     lambda r: resume(frozenset({"attention", "coordinate"}), frozenset({"attention"}), reading=r),
     "any_answer_resumes")
case("all_blocking_reports_must_resolve", "C44: another report still blocks the task", False,
     lambda r: resume(frozenset({"question1", "question2"}), frozenset({"question1"}), reading=r), "any_answer_resumes")
case("redirect_waits_destination", "C44/C46: referenced route has not answered", False,
     lambda r: resume(frozenset({"attention", "destination"}), frozenset({"attention"}), reading=r), "any_answer_resumes")
case("resolved_but_other_wait_remains", "§10.3: response is not eligibility", False,
     lambda r: resume(frozenset({"question"}), frozenset({"question"}), eligible=False, reading=r))

case("unanswerable_delta_waits_with_human_attention", "S-3 original carry restored at design level",
     ("WAITING", "READY"), lambda r: intake(answerable=False, reading=r), "today_intake")
case("fe_answer_does_not_classify", "R147/C45 no invented origin", ("WAITING", "WAITING"),
     lambda r: intake(answerable=False, answered=True, reading=r))
case("spent_budget_attention", "R145/C45 attention without another iteration", ("WAITING", "READY"),
     lambda r: intake(iterations=3, reading=r), "today_intake")
case("spent_budget_answer_no_reset", "C45: answer is not budget authority", ("WAITING", "WAITING"),
     lambda r: intake(iterations=3, answered=True, reading=r), "reset_budget")
case("classification_precedes_spent_budget", "R145 sole discharge predicate before budget", ("ANSWERED", "ABSENT"),
     lambda r: intake(iterations=3, classifications=True, reading=r))
case("disposition_precedes_spent_budget", "R145/R146: standing disposition", ("ANSWERED", "ABSENT"),
     lambda r: intake(iterations=3, disposition=True, reading=r))
case("budget_one", "R145 policy value 1, no answer-created reset", ("WAITING", "WAITING"),
     lambda r: intake(iterations=1, budget=1, answered=True, reading=r), "reset_budget")
case("legitimate_budget_increase", "C45: changed policy is distinct from answering", ("READY", "ABSENT"),
     lambda r: intake(iterations=3, budget=4, answered=True, reading=r))
case("ended_intake_object", "S-3: object ends both steps", ("ABSENT", "ABSENT"),
     lambda r: intake(exists=False, answerable=False, reading=r))

# Existing exceptions are controls; proposed common semantics must not overwrite them.
for kind in ("pem", "fence", "late"):
    a = Attention(kind)
    h = Answer("old", (kind, "e1"), "ACCEPT")
    for token in TOKENS:
        case(f"control_{kind}_{token.lower()}", "R30/R81/SD-168 narrow outcomes preserved",
             "ADMIT" if token in {"ACCEPT", "REJECT"} else "SCHEMA_UNSUPPORTED",
             lambda r, a=a, h=h, token=token: admit(a, replace(h, outcome=token), reading=r))
    case(f"control_{kind}_supersession_refused", "R30/R81 retain AUTH_SUPERSEDES", "AUTH_SUPERSEDES",
         lambda r, a=a, h=h: admit(a, replace(h, id="new", supersedes="old"), (h,), reading=r))
    case(f"control_{kind}_count", "R30 latest versus R81 first remains explicit",
         "new" if kind == "pem" else "old",
         lambda r, a=a, h=h: counted(a, (h, replace(h, id="new", outcome="REJECT", position=3)), r).id)
case("fence_unsettled_priority", "R84: NOT_SETTLED before target", "NOT_SETTLED",
     lambda r: admit(Attention("fence", settled=False), Answer("f", ("wrong",), "ACCEPT"), reading=r))
case("recovery_base_must_contain_event", "SD-204 human carrier recovery event", "REF_BASE",
     lambda r: admit(Attention("late", recovery_event=8), Answer("l", ("late", "e1"), "REJECT"),
                     base_position=7, reading=r))

case("wrong_target_supersession", "C42: author correction cannot reach another event", "OBLIGATION_NOT_DERIVED",
     lambda r: admit(A, replace(H, target=("report", "e2"), supersedes="h1"), (H,), reading=r))
case("lost_answer_allows_new_human", "§3.4: withheld answer cannot monopolize reopened attention", "ADMIT",
     lambda r: admit(A, replace(H, id="new", actor="human-b", position=4), loss((H,), 2), reading=r))
case("lost_source_not_invented", "§15.2: abandoned source interval cannot be enumerated",
     (False, "ABSENT", "COORDINATE", None), lambda r: view(replace(A, present=False), loss((H,), 2), r))
case("moot_does_not_remove_veto", "§6.8/§5.10: event acknowledgment is not a failure disposition",
     (False, "CLOSED", "VETO", "m"),
     lambda r: view(Attention("disagreement", remedy="VETO"),
                    (Answer("m", ("disagreement", "e1"), "MOOT"),), r), "answer_repairs")
case("redirect_requires_content", "C43: redirect's explanation is retained", "SCHEMA_RECORD",
     lambda r: admit(A, replace(DH, content=None), routes=(Route("route", "e1"),), reading=r), "contentless_answer")
case("answer_has_no_redirect_member", "C43 closed form", "SCHEMA_RECORD",
     lambda r: admit(Q, replace(QH, redirect="route"), reading=r))
case("acknowledged_condition_can_be_corrected", "C42/C45: WAITING entry permits exact author correction", "ADMIT",
     lambda r: admit(N, replace(NH, id="new", supersedes="nh"), (NH,), reading=r), "no_supersession")
case("ended_condition_does_not_reopen_on_loss", "C45: no source condition, no attention",
     (False, "ABSENT", "NONE", None),
     lambda r: view(replace(N, present=False, remedy="NONE"), loss((NH,), 2), r))
for kind in TABLE:
    a = Attention(kind)
    rec = Answer("h", identity(a), "ANSWER", content="answer-object")
    case(f"f1_{kind}", "GR13/C-G7: draft and fixtures never authorize real-ledger answers", "SCHEMA_UNSUPPORTED",
         lambda r, a=a, rec=rec: admit(a, rec, reading=r, fixture_enabled=False))
