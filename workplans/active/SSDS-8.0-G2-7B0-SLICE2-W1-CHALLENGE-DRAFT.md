---
kind: ssds-serious-challenge
challenge_id: SC-7B0S2-W1
protocol_version: 7.2.1
target_system_version: 8.0.0
proposed_revision: 4
status: raised; checked by Codex Astra at 013fc966; stakeholder chose option A as the direction (SD-293); amendment text owed
base_commit: 1ee2d87789250af52ec81c5a9af570e95fc140d5
challenges: amendment A14 (catalogue §13.5 coverage witnesses; Manual §§13.5, 16.6), with catalogue §10.2
---

# SERIOUS CHALLENGE SC-7B0S2-W1: a gate can have no task that supplies its coverage

**The problem.** On activated `/4`, an UNQUALIFIED gate acceptance needs coverage witnesses: task results, bound to
exactly the subject revision `T`, that together examined every source for `T`. Two situations leave none to be had:

1. **The duties are answered.** The exact-`T` tasks are the revising review (`NATIVE` D1 and D2), the reviewer's `ACCEPT(T)`
   and a `REVALIDATE` of either. Once they are answered, no task can read a later source. When an author's own revision
   assessment counts on D1 or D2, no such task exists at all.
2. **The authors are unknown.** An agent's review is never independent of unknown authors, so it cannot be a witness, even
   while a duty exists. This covers genesis baselines and imports, absorptions or restores without a recorded producer,
   including the D1 and D2 third exit after a fence (7b-iv T9 and T24). A recorded restore of recorded content is not affected.

These affect any domain with such a gate. Other gates work. A QUALIFIED acceptance stays possible but never discharges one.

**Why the accepted text does not cover this.** Manual §13.5 gives a late *gap* the human route. Coverage has no such
supplement. Catalogue §13.5 also admits an `INVESTIGATE` result as a witness, with no independence requirement, but today's
investigation duties target a plan item or an intake object, never `T`.

**Evidence, on real signed records.** The first probe and its log are in `qualification/ssds80/SC-7B0S2-W1-PROBE.*`. The
check is `qualification/ssds80/SC-7B0S2-W1-CHECK-5197B188-CODEX.md`.
- **Case 1:** an author-assessed D1 subject has one counting result, no revising review and `UNKNOWN` coverage (the check).
- **Case 2:** a D1 revising review gives `COMPLETE`. The subject's acceptance is then admitted, coverage falls to
  `PARTIAL`, and no exact-`T` task remains (the probe).
- **The limit:** a D3 subject reaches `COMPLETE` through `ACCEPT(T)`, loses it to a report and regains it, because the
  acceptance is still unanswered (`tests/ssds/test_gate_slice2b_readings.py` on `claude/2b-repairs`).
- **Unknown authors:** signed tests on `claude/2b-build` refuse the acceptance, with `OBLIGATION_GATE_COVERAGE`, on genesis
  content and on both third exits. The second check is `qualification/ssds80/SC-7B0S2-W1-RECHECK-013FC966-CODEX.md`.

## Options

| | Change | Cost, and what is still to design |
|---|---|---|
| **A** (recommended) | **Investigation on request.** An admitted request for coverage of `T` issues one investigation bound to `T`. Its result is a witness. A later source needs another request. | An A14 and §10.2 amendment. Someone must ask. Recommended rule: a fresh reader outside the recorded authors and their lineages, with unknown authors disclosed. To design: who may request; the frame, retries, rebase, abandonment and integration; and how the request itself counts as examined. |
| **B** | **Human coverage statement.** An authorized human records, before the gate, which sources they examined. | An A14 amendment, a new typed statement and a narrow exemption for the statement itself. The human vouches for every source, again after each new record. |
| **C** | **Automatic coverage investigation.** SSDS issues A's task itself when a gate decision needs it. | As A, plus rules that avoid circular derivation and endless repeats, and that cover a later decision on an answered gate. |
| **D** | **Restrict the product.** Keep these gates waiting. | Give up full acceptance for author-assessed D1 and D2 revisions, unknown-author baselines and fence returns, and some later decisions. The affected requirements and tests change. |

**Recommendation: A**, as the direction to design. It serves both situations and every domain, and can repeat. Its trigger is
a record, not the state of coverage, which avoids the self-call the first check found. It supplies a reading, not a pass: an
investigator cannot clear an existing gap, and every other gate condition stays.

**Changed from revision 3:** A and C issued a *review*, which cannot serve content of unknown authors. They now issue an
investigation. Letters are unchanged.

**After the decision.** The chosen option gets amendment text, a cross-family check and the stakeholder's acceptance
before any build. Until then the affected cells fail closed, so no gate passes wrongly. This decision does not accept the slice 2b
build.

Asserter: Claude (AI, Claude family), coordinator of this plan. Governing SSDP 7.2.1. Not examined: option A in code, and
whether any admitted project policy already declares a gate.
