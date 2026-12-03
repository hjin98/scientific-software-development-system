---
kind: ssds-serious-challenge
challenge_id: SC-7B0S2-W1
protocol_version: 7.2.1
target_system_version: 8.0.0
proposed_revision: 3
status: raised; narrowed by the Codex Astra check at 5197b188, its options corrected after the Codex Sol review at 2b5900fc; stakeholder decision owed
base_commit: 1ee2d87789250af52ec81c5a9af570e95fc140d5
challenges: amendment A14 (catalogue §13.5 coverage witnesses; Manual §§13.5, 16.6), with catalogue §10.2
---

# SERIOUS CHALLENGE SC-7B0S2-W1: nothing can refresh a gate's coverage once the review duties are answered

**The problem.** On activated `/4`, an UNQUALIFIED gate acceptance needs coverage witnesses: task results, bound to
exactly the subject revision `T`, that together examined every source for `T`. Only these issued tasks are bound to exactly `T`:

| Task | Exists | Can be a witness |
|---|---|---|
| revising review, `REVIEW(s, r)` | `NATIVE` D1 and D2, only until one revision assessment counts | yes |
| reviewer's `ACCEPT(T)` | until the acceptance is admitted; a human's duty in D1 and D2 | yes, with a co-submitted subject review (detailing §12.1) |
| `REVALIDATE` of either result | only when that result stops being current and is still needed | yes |

**What follows.**
1. **D1 and D2, the ordinary case.** When the author's own revision assessment counts, no revising review is issued, and
   `ACCEPT(T)` is a human's. No task can supply a witness, so the gate can never be fully accepted on that revision.
2. **Every domain.** A later record at `T` reopens coverage: a report, the acceptance itself, another gate's decision.
   Once the duties above are answered, no task can close it again. Only a new revision helps.

A QUALIFIED acceptance stays possible but never discharges the gate.

**Why the accepted text does not cover this.** Manual §13.5 accepts that a late *gap* can wait after an answered review,
and gives the human route as the supplement. Coverage has no such supplement. The slice 2 detailing's G05 and G09 expect
later and repeated decisions to succeed.

**Evidence, on real signed records.** The first probe and its log are in `qualification/ssds80/SC-7B0S2-W1-PROBE.*`. The
check is `qualification/ssds80/SC-7B0S2-W1-CHECK-5197B188-CODEX.md`.
- **Case 1:** an author-assessed D1 subject has one counting result, no revising review and `UNKNOWN` coverage (the check).
- **Case 2:** a D1 revising review gives `COMPLETE`. The subject's acceptance is then admitted, coverage falls to
  `PARTIAL`, and no exact-`T` task remains (the probe).
- **The limit:** a D3 subject reaches `COMPLETE` through `ACCEPT(T)`, loses it to a report and regains it, because the
  acceptance is still unanswered (`tests/ssds/test_gate_slice2b_readings.py` on `claude/2b-repairs`).
- **Not run:** any positive gate acceptance, since both ACCEPT stops are in place.

## Options

| | Change | Cost |
|---|---|---|
| **A** (recommended) | **Coverage review on request.** An admitted request for coverage of `T` derives one `REVIEW(T)` task. Its result is a witness. A later source needs another request. | An A14 and §10.2 amendment: one new trigger and a typed request. Someone must ask, and a reviewer must be available. Still to design: how a request binds to a candidate's frame, and what happens to it on a retry, rebase, abandonment or integration. |
| **B** | **Human coverage statement.** An authorized human states, in an answer before the gate, which sources they examined. | An A14 amendment and a new typed answer. The human vouches for every source, again after each new record. The answer needs its own exemption, or it would itself be a new unexamined source. |
| **C** | **Automatic coverage review.** As A, but SSDS derives the task itself whenever an owed gate's sources are not all examined. | As A, plus separating coverage from the derivation of obligations: the check showed the direct form calls itself. It also needs rules that stop endless repeats, and more work on every derivation. |
| **D** | **Restrict the product.** Accept that these gates cannot be fully accepted, and change what expects it. | D1 and D2 gates on author-assessed revisions can never be fully accepted. Capabilities the detailing expects are given up, which needs the stakeholder's explicit decision, not only a disclosure. |

**Recommendation: A**, as the direction to design, not as a finished design. It should serve every domain and can repeat.
Its trigger is a record and not the state of coverage, which avoids the self-call the check found and makes each repeat
deliberate. A reviewer does the reading, and the human still decides the gate. If asking by hand proves a burden, C can be
added later on top of it.

**Letters changed from revision 1:** its A is now C, and its plan-item option C is no longer offered. The current A is new.

**After the decision.** The chosen option gets amendment text, a cross-family check and the stakeholder's acceptance
before any build. Until then the affected cells fail closed, so no gate passes wrongly. This decision does not lift a gate
ACCEPT stop.

Asserter: Claude (AI, Claude family), coordinator of this plan. Governing SSDP 7.2.1. Not examined: option A in code, and
whether any admitted project policy already declares a gate.
