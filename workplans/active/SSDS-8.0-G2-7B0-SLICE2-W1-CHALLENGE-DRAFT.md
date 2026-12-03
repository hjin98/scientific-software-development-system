---
kind: ssds-serious-challenge
challenge_id: SC-7B0S2-W1
protocol_version: 7.2.1
target_system_version: 8.0.0
status: raised; independent check and stakeholder decision owed
base_commit: 1ee2d87789250af52ec81c5a9af570e95fc140d5
challenges: amendment A14 (catalogue §13.5 coverage witnesses; Manual §§13.5, 16.6), with catalogue §10.2
---

# SERIOUS CHALLENGE SC-7B0S2-W1: most gates can never get a coverage witness

**The problem.** On activated `/4`, an UNQUALIFIED gate acceptance needs a coverage witness: a task result, at the exact
subject revision `T`, that examined every source for `T`. Catalogue §13.5 accepts results of `INVESTIGATE`,
subject-triple `REVIEW` and `REVALIDATE` of those, each with an obligation bound to exactly `T`. The obligations SSDS
derives (catalogue §10.2) almost never meet that:

| Witness kind | What its obligation targets | Exactly `T`? |
|---|---|---|
| `INVESTIGATE` | a plan item | never |
| `REVIEW` | a transformation or an integrated result | never |
| revising `REVIEW(s, r)` | a subject revision; only for a `NATIVE` D1 or D2 subject, only until one assessment counts | yes, once |
| `REVALIDATE` | an earlier result, only when that result stops being current and is still needed | as its original |

**What follows.**
1. **D3 and D4:** no witness is possible. Every UNQUALIFIED acceptance is refused `OBLIGATION_GATE_COVERAGE`. A QUALIFIED
   one never discharges a `GATE`, so the gate stays open forever.
2. **D1 and D2:** there is one witness. Any later record at `T` reopens coverage and nothing can close it: the subject's
   acceptance, another gate's decision, a QUALIFIED decision, a routine report. A domain with two gates can never
   discharge both on one revision.

**Why the accepted text does not cover this.** Manual §13.5 accepts that a late *gap* can wait after an answered review,
with the human route as the supplement. Coverage has no human route, and no text says D3 and D4 gates cannot be covered.
The slice 2 detailing's G01, G05, G08 and G09 expect such acceptances to succeed. SD-289's exact-target reading did not cause this: the
broader predicate in the code refuses the same `REVIEW` and `INVESTIGATE` results.

**Evidence.** [Probe](../../qualification/ssds80/SC-7B0S2-W1-PROBE.py.txt) and
[log](../../qualification/ssds80/SC-7B0S2-W1-PROBE.log), on real signed records at the base commit:
- A `NATIVE` D4 subject with a gate derives `ACCEPT`, `GATE`, `HUMAN_ATTENTION` and `REALIZE`, and no witness kind.
- A `NATIVE` D1 subject derives one `REVIEW_REVISION`. Its result gives `COMPLETE`; the obligation then disappears. The
  subject's ordinary acceptance is admitted, coverage becomes `PARTIAL`, and no task can restore it.
- The log also shows one open `REVIEW {transformation}`, which the table above excludes.
- Derived by reading, not run: the second-gate and QUALIFIED-then-UNQUALIFIED cases (both gate ACCEPTs are still stopped).

## Options

| | Change | Cost |
|---|---|---|
| **A** (recommended) | Derive a subject-triple `REVIEW(T)` while a `GATE` on `T` is owed and some source for `T` is unexamined. It uses an existing review kind and target type. Its identity carries the previous covering result, so a later source brings a new task. | An A14 and §10.2 amendment: a new trigger. More review tasks. Derivation cost for gated subjects. Needs a rule that stops repeats when a review makes no progress, and a proof that the new obligation does not feed its own derivation. |
| **B** | Let an authenticated, policy-authorized human state coverage in an earlier answer to a typed question, like the gap route. | An A14 amendment and a new typed content form. The human vouches for every source, each time. No new obligation. |
| **C** | Let an `INVESTIGATE` plan item name the subject it examines, resolved to `T` at issue. | An A14 and plan-grammar amendment. Each new source needs a plan change and its acceptance. An investigation cannot now target a revision that exists only in a candidate's frame. |
| **D** | Keep the contract and disclose that only a first D1 or D2 gate can be fully accepted. | `/4` domains with D3 or D4 gates, or two gates, cannot finish governed work. |

**Recommendation: A.** It is the only option that works in every domain and frame, repeats when sources change, and puts
the examination on a reviewer. A human still decides each gate. A needs its own checked amendment text before any build.

**Meanwhile.** Everything listed as not waiting in the slice 2 detailing §12.4 can be built. The affected cells fail
closed, so no gate passes wrongly. Deciding this does not lift a gate ACCEPT stop.

Asserter: Claude (AI, Claude family), coordinator of this plan. Governing SSDP 7.2.1. Not examined: option A's recursion
and cost in code, and whether any admitted project policy already declares a D3 or D4 gate.
