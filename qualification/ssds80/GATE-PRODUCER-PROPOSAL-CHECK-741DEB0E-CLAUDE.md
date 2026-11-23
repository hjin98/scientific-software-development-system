# Cross-family check of the gate-producer survey and proposal `741deb0e`

Governing SSDP **7.2.1** (from the brief). Reviewer: Claude-family (Claude Opus 5.5), cross-family independent
reviewer of a GPT-family author's (Codex Astra) survey and proposed detailing; this check runs the `software-design`
Review contract. It is decision support only. It accepts nothing, and the candidate is not a plan part.

**Verdict: NO-PASS for the proposal as decision support.** Four blockers. Each is a text repair. B1 and B2 change the
costs of the options the stakeholder would weigh. The survey itself is largely correct: GP-1 and GP-5 are confirmed,
GP-2 is confirmed and turns out to be wider than reported, and GP-3/GP-4 are confirmed with one material exception
(SC-GP-R1 below).

| Item | Identity (verified) |
|---|---|
| Candidate | `codex/gate-producer` at `741deb0ef526d4f96ffd7f976741f7a28d0b1c48`, parent `514344de` (plan rev 208, `claude/7b-detailing`) |
| Only change | `workplans/active/SSDS-8.0-G2-GATE-PRODUCER-PROPOSAL-DRAFT.md`, blob `8966913194c8…`, SHA-256 `0a10b0b4…3f` (matches report) |
| Bundle | `codex-gate-producer.bundle` verifies okay; SHA-256 `19e23888…5b5a`; head 741deb0e; requires 514344de |
| Baseline owners read | Manual blob `38f75696`, register `d08bc4b1`, engine `c66f1c6d`, at 514344de (read in a scratch clone outside the repo) |

## SERIOUS CHALLENGE (proposed) first

**SC-GP-R1: accepted D3 assigns no producer to the "known missing realized records, each classified" population
that Manual §16.6 tells Admission to refuse on.** This is a challenge to D3 completeness. It does not block this
review's use of the proposal, but it changes what option A costs.

- **Owner text.**
  - Manual §16.6 (l.1045, 1051), and catalogue §16.6 (l.1817, 1823) likewise, require the evidence core to list
    "known missing realized records, each classified" into five classes, "each section a deterministic projection
    of records".
  - Admission must refuse an UNQUALIFIED ACCEPT "while the evidence core lists … a missing record classified
    material uncertainty or blocker".
  - The SSDP 7.2.1 doctrine it realizes (`source/shared/references/scientific-inspectability-and-initiative.md`
    l.143-152) only says the classification happens "through the evidence/workflow owners".
- **No carrier exists.**
  - The Manual's enumerated slot vocabulary (§13.5, l.837) and catalogue §13.5's slot table (l.1544-1559) have no
    slot carrying those classes.
  - At the baseline only `claims`, `delegate_returns`, `deviations`, `findings` and `revision_assessments` have typed
    forms (`ledger/schema.py` `_GENERAL_TYPED`, probed). `retention` and `null_envelope` are prose references or
    `NONE` only.
  - Finding materiality is `ROUTINE/MATERIAL/CRITICAL` (schema l.297), not the five classes.
  - The renderer prints a fixed line, "known missing realized records: Admission classifies them (Phase F); none
    recorded" (`interface/render.py` l.769). It names a classifier that does not exist, so it is a misleading
    realized record in every gate brief rendered today.
- **Consequence.**
  - The proposal's "unsettled source item P0-M" (§5, l.170-177) is conditional: Stage S only "if that cannot be done
    without new schema or semantic force". The evidence shows that condition holds at the baseline.
  - Any mechanical classification needs either (a) a typed slot or field, a schema change through §3.6/§27.2
    `SCHEMA_MIGRATION`, and a change to Manual §13.5's enumerated vocabulary if it is a new slot; or (b) a mapping
    from existing records (for example `findings`/`INSPECTABILITY_GAP`, `BLOCKER` reports) to the five classes, a
    semantic decision no owner has made.
  - Either way it is a "needed behaviour with no row" and goes to Stage S first (register §5.6), with a Manual
    question if (a) is chosen.
  - Without it, §16.6's refusal over classified records is vacuous. The UNQUALIFIED path then rests only on the
    holder's `adequacy` judgment. The proposal rightly refuses that as a silent interim (l.176), so the UNQUALIFIED
    positive path cannot be built at D4 alone.
- **Search limits.** I searched the Manual, catalogue, schema/slots, renderer, SSDP source and the Manual review
  records (grep for the class names and "missing realized"). I did not search Stage S model cases, every L-part
  detailing, or private or `/tmp` records. A Stage S row I did not find would dissolve this challenge.
- **Route.** Stage S (the register owner) first, then the Manual's owner if a slot is added. The stakeholder decides
  whether to commission it.

## SC-7BI-BUILD-GATE-1: upheld, with a narrower scope

**Confirmed.**
- `_ACCEPTED` (engine l.2015-2058) has no `GATE_DECISION` entry and `_shape` (l.2148-2168) has no gate shape, so
  `supported_target` is false and `gated` refuses positive admission `SCHEMA_UNSUPPORTED` on every system. The table
  does not depend on the system.
- The stop report's D1/D2 trajectories reproduce in the author's harness log.
- Revision 208 calls 7b-i's prerequisites complete while carrying N4 (no positive `GATE_DECISION` admitted, to L10;
  GL l.7276). It does not reconcile 7b-i R11 ("actual revision-review/acceptance/gate records", l.532) or slice 2's
  rule that full T16/T21 pass before guard removal (l.581, 585-586). That conflict is real.

**Narrower than stated.**
- The six cutover conditions do not need a passing gate. Manual and catalogue §19.5 conditions (1)-(6) contain no
  gate. Register row l.388 / SD-230 read "the cutover gate" as the native subject's ordinary gates, with no separate
  system gate.
- 7b-i R5 keeps "ordinary human gates … at their existing integration/discharge owners" (l.355-356). T16's expected
  value is "ordinary gates remain owed" (l.613).
- In code, the carrier item's predicate reads only the item's own `gates` (`derivation/items.py` l.851-852), not the
  domain policy's `ordinary` gate. The fixture item declares none.
- So what is blocked is T16/T21's positive gate step and, through slice 2's "all … before guard removal" ordering,
  guard removal. A cutover integration whose carrier item declares no gate is not blocked. This rests on reading
  owner text and code; I did not run an integration.
- Whether R11 means a positive ACCEPT is the 7b-i owner's reading to confirm. The stop report said so itself
  ("Any alternative reading … needs an explicit owner reconciliation").

## GP verdicts

| ID | Verdict | Basis |
|---|---|---|
| GP-1 | **Confirmed** | Code as above. Search: no plan row or decision schedules positive gate admission. Phase F staged it fail-closed (c9c937d6 re-check, F plan l.2210-2225). F121 only prepares `decide`. Item 142 (SD l.1810) and GL rev 189/190 carry L9d T9's gate half to L10. Rev 208 carries N4. Phase F's group-3 admission half (register §5.2/§5.3) never listed gate admission (N5). I found no waiver of 7b-i R11. Reach limits under "Not examined". |
| GP-2 | **Confirmed and wider** | Reproduced (`review/claude_probe.log`). A core-less holder REJECT is salvaged and turns the ordinary gate `REFUSED`. A REJECT on a nonexistent gate is salvaged, leaving the real gate OPEN. **New:** a REJECT from an authenticated, trusted human who is **not** in `gate_holders` is salvaged and also turns the gate `REFUSED`. That is a veto by a human the policy does not authorize (catalogue §3.4: "authenticated gate holder"; Admission `authorize._record_codes` has no holder check). A REJECT naming a nonexistent subject revision in a frame is salvaged too, but Phase F's REF_TARGET reading applies only to ADMITTED records (F plan l.2202), so that case is weaker. **On the real shadow ledger it is unreachable** (GP-5), so this is not urgent. |
| GP-3 | **Confirmed** | `Support.qualified` checks acceptors only for ACCEPTANCE (support.py l.474-485). Holders filter only eligibility (l.513-525). `Workflow.answer` takes any authenticated human, which is how a non-holder REJECT answers and refuses the gate. The renderer line is fixed text. Legality's revision-first check exists (legality.py l.369-378) but ignores the outcome (N6). |
| GP-4 | **Confirmed, except one point** | Owners exist and are cited correctly: §3.4/§3.5, §4.1/§4.3 with the catalogue row l.599 and register l.173 (SD-35 read through item 31: `record` only on required premises, `standing` on counting revision assessments), §5.5 minimum and P cap, §5.10(c)/(d) veto by existence, §5.10(f) with no independence for gate holders, §8.3 steps 2/3/6/7, §10.2-§10.5, §16.6/§16.8, §22.3 `NOT_SETTLED`. Implementing these is D4. **Exception:** the classified-missing-record exclusion has no owned source (SC-GP-R1). So "the semantic operation is D4" holds for every check except that one, and the UNQUALIFIED ACCEPT path needs Stage S first. |
| GP-5 | **Confirmed** | `_BOUNDARY_KINDS = frozenset(_ACCEPTED)` is taken at l.2030, before Phase G's additions. `shadow_boundary` refuses both outcomes (probe e). It is the entry policy of the only production composition (`cli.Composition.admission` → `observe_only`), applied in `submit`, `admit` and `admit_lifecycle` before validation. The other production constructor (`fixture_collection_admission`) admits only a Dispatcher `INTAKE_OFFER`. Putting the kind after l.2030 keeps F1 closed. Not examined: whether the real ledger holds any `GATE_DECISION` from before F1 (N2). |

## Blockers in the proposal

**B1: the cost of option B is overstated, and an open owner reading is stated as settled.**
- §1 (l.15) states as settled that "Readiness plus a retained refusal does not satisfy that acceptance". §7 B
  (l.319-324) says B gives "no demonstrated … D1-D2 cutover completion" and implies an exit change.
- Owner text: Manual/catalogue §19.5 conditions (1)-(6); register l.388 / SD-230; 7b-i R5 l.355-356 and T16 l.613.
  The fold, trial and replay cells do not need a gate.
- On the exit: Phase G plan step 12 (l.169: "each case executed at its real owner, or reported unexecuted with its
  owner and decision") and GL L10 (l.170: "every item still failing closed, each with its owner") already provide
  for unexecuted cells. Register §5.5 adds "a group not executed is reported as unexecuted, never as passed".
- **Repair:** state that B leaves undemonstrated the post-cutover native gate decision (fresh-run eligibility,
  discharge, D1/D2 validity) and any carrier whose item declares a gate, not the cutover itself. State that B is
  disclosure within the existing exit form, needing the 7b-i owner's reading of R11 plus the stakeholder's decision,
  and that it is not a change to the exit. Restore the stop report's caveat that the reading of R11 is open.

**B2: option A's prerequisites are understated.**
- GP-4 and the recommendation (l.24, 27-29, 127-130) present 7b-0 as a D4 build conditional on slice-0 closure.
- Owner text: SC-GP-R1's citations; register §5.6 ("a needed behaviour with no row, returns to Stage S"); Manual
  §3.6 (schema change only through `SCHEMA_MIGRATION`).
- **Repair:** say that on present evidence P0-M needs a Stage S item, and possibly a Manual §13.5 change, before the
  UNQUALIFIED positive path can be built. Make this explicit in option A and its stakeholder question (1).
- Add the remaining alternative: a producer whose classified-missing-record exclusion is disclosed as vacuous
  because no producer exists. That too needs an owner decision. The proposal's ban on "none recorded" interims holds
  until such a decision exists.
- A QUALIFIED-only interim unblocks nothing: QUALIFIED caps the gate at `P`, and `GATE` never discharges
  provisionally (`state.NEVER_PROVISIONAL`; Manual §10.5).

**B3: slice 1's acceptance cannot be met as written.**
- P3 slice 1 (l.250) requires "T1–T9 and T12 … while positive route stays stopped".
- T1 (ACCEPT admitted), T5 (eligible P cap), T7's positive half, T8's "fresh gate works" and T9 (holder minimum)
  each need positive admission. That only exists after slice 2 changes `_ACCEPTED`. The proposal itself forbids an
  "accept anyway" path (l.228).
- Owner text: the proposal's own P2 (l.227-229) and §31.2 real-owner rule.
- **Repair:** limit slice 1 to the refusal and REJECT halves (T2-T4, T6's missing-minimum, T12's projection, T3/T9's
  non-holder veto refusal), and move the positive halves to slice 2.

**B4: the existing expected values the adverse repair would change are not named.**
- The pinned regression `tests/ssds/test_gate_lift_l8e.py` `TheSalvageExclusion.test_a_humans_gate_reject_in_a_rejected_request_is_still_salvaged`
  (GL rev 141/R151, l.5975-5983) salvages a REJECT on gate `"g"`, which no policy declares, with a synthetic core
  `D`. Under P1's checks it would be refused.
- GL rev 141 says changing what is salvaged "would, as R25 says, need the stakeholder". The proposal asks for the
  scope decision (l.330), but neither the stakeholder nor the builder is told that this accepted expected value
  flips.
- My finding of a non-holder veto (GP-2) strengthens the case for the repair and belongs in the same decision.
- **Repair:** list each existing test and expected value the repair changes, with its owner. The repair must keep a
  valid-REJECT salvage control (a real policy gate, a retained core, a holder).

## Notes

- **N1.** Broaden GP-2's statement to the non-holder veto and the frame-revision case. T2/T3 already cover them as
  future negatives.
- **N2.** Before derivation semantics change (holder default, the answered rule), the stakeholder as operator could
  check the real shadow ledger for any admitted `GATE_DECISION`. This follows SD-234's precedent at SD l.1776. F1
  bars the agent from that ledger, and "historically admitted bare-core REJECTs remain readable" (l.236) assumes
  something unverified.
- **N3.** The activation default ("each existing supported system", l.233) follows the lift precedents (L3b
  `TASK_RESULT`, L9c `ITEM` review). It departs from the new-system-ID precedent (SD-196, SD-202, SD-229: earlier
  systems keep their refusals). Slice 0 should choose, citing both. It is already listed as an open item.
- **N4.** The unblock list's Q07-Q09 are acceptance/binding witness cases. They depend on the gate only through 7b
  receipts. Q16 depends on it directly.
- **N5.** The G3 package will not show positive gate admission as a gap. Register §5.2 puts group 3's admission half
  in Phase F, and group 3 carries gate discriminators (b46c250 N4 "an admitted gate kept above `F`", d94a293 N3,
  575dc78 N5/f7419d5 N4). Yet `PHASE-F-EXIT-EVIDENCE-SSDS-8.0.md` lists no gate case among group 3's admission half,
  executed or unexecuted; only Phase D's derivation half covers them. The hand-back list should add that accounting
  row.
- **N6.** The legality revision-first check (`legality.py` l.370) does not test the outcome. Manual §8.3 step 7
  refuses only a passing acceptance or gate ACCEPT. Today a salvaged native D1/D2 REJECT never reaches it (probe 2:
  frame mode NATIVE, REJECT admitted). If P2 runs the gate's own checks "in the ordinary authenticated path and its
  rejection fixed point/cascade" for both outcomes, the check must stay ACCEPT-only, or valid native REJECTs would
  be lost. Add a T7 adverse control.
- **N7.** Correct as written: F1 placement after l.2030; no producer exposure on the real ledger; no author
  independence for gate holders; a co-submitted assessment cannot bootstrap; `NOT_SETTLED` only for fence-linked
  decisions; derived effect left to Support/Workflow. The 16-row matrix's owners are correctly cited. The renderer's
  "Admission classifies them (Phase F)" should be added to the inspectability gaps GP-3 names.

## Decision I would put to the stakeholder

**A positive ordinary gate cannot be admitted, and one input to the gate rule (classified missing records) has no
owner.**
- **A:** commission a Stage S item for the missing-record source, then 7b-0 (with the adverse/holder repair and the
  changed L8e expectation), then 7b-i slice 2 unchanged.
- **B:** have the 7b-i owner confirm R11 as covering cutover conditions and integration only. Positive-gate cells
  (T16/T21's gate step and the post-cutover native gate) are disclosed unexecuted at L10 under the existing exit
  form, and the adverse/holder repair is decided separately.
- **C:** keep the stop.

Independently of the choice: decide whether the non-holder-veto/salvage repair proceeds now, since it is unreachable
on the real ledger and fixture-only. Also decide whether to run the operator check of the real ledger.

## Executed evidence

- **Probe 1.** `review/claude_probe.py`, one process, after `cat /proc/loadavg` = `11.71 7.29 4.65` on 32 CPUs.
  - Scratch clone of 514344de outside the repository. Interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python`
    from `orchestrator/`, `PYTHONPATH=src:.`, with the author's `evidence/inherited_prerequisites.py` as its fixture
    source.
  - 4 tests, 12.125 s, OK. Log `review/claude_probe.log`.
  - (a) Holder core-less REJECT: admitted, gate REFUSED.
  - (b) Nonexistent gate: admitted, real gate OPEN.
  - (c) Non-holder human REJECT: admitted, gate REFUSED.
  - (d) Nonexistent revision in frame: admitted, gate OPEN.
  - (e) `shadow_boundary` refuses ACCEPT and REJECT with "its checks belong to a later phase (F1)".
- **Probe 2.** `review/claude_probe2.py`, one process, load `5.29 5.94 5.29`. D2 and D1 each OK (about 2.6 s each).
  Native-frame REJECT admitted with no standing premise (N6). Log `review/claude_probe2.log`.
- **SHA-256 of probe artifacts.**

  | Artifact | SHA-256 |
  |---|---|
  | `claude_probe.py` | `0fee7a10…3a56` |
  | `claude_probe.log` | `eee11375…5c79` |
  | `claude_probe2.py` | `0ed1d7bc…9f02` |
  | `claude_probe2.log` | `9e57b505…c93` |

- **Author evidence.** Probe, log and inherited-module hashes match the report. The author's log shows one 5-test
  run (l.7135). The bundle verifies.
- **Not run.** No full SSDS, protocol or package suite, and no mutants. Nothing was built.

## Not examined

- The real shadow ledger, which is off limits.
- `/tmp` review records cited by the plans (for example `/tmp/claude-1000/l8e-check3/`).
- Stage S model cases in full, and every L-part detailing in full (only L9d, L9g, 7b-i and 7b-iv grep).
- The author's 1.45 MB log beyond targeted greps, the 7b-i build log, and Phase D/E exit evidence.
- Commit-by-commit history.
- PEM: the author's resolution (no SSDS coverage) is taken as their record. I did not revalidate it, and PEM stayed
  cold here.
- The 7b-i integration without a gate (B1's claim rests on reading owner text and code).
- Native issue services and network (none exist or were allowed).

## Required answers

1. **Material findings:**
   - SC-GP-R1 (proposed).
   - SC-7BI-BUILD-GATE-1 upheld, with the narrower scope above.
   - The non-holder gate veto through salvage, fixture-only (GP-2).
   - B1-B4 and N1-N7.
   - The misleading renderer line in every gate brief (an inspectability gap).
   - No scientific finding. No agents or delegates were launched.
2. **Realized results / gate evidence:** I produced and reviewed synthetic engineering diagnostics only, on signed
   scratch fixtures with no product edits. There are no scientific results and no human gate evidence.
   - Examined: the owner text and code listed above, the author's and the stop report's evidence, and five new
     scenarios plus two outcome-domain variants.
   - Materially unexamined: as under "Not examined".
   - Materiality basis: could the finding change the stakeholder's choice, the admissibility of a gate lift, or F1
     exposure?
3. **Variants:** one unchanged baseline. Two diagnostic harnesses, each run once. Probe 1 has five scenarios, (a)-(e).
   Probe 2 has one scenario in two domain variants (D2, D1).
   - Probe 2 was added after seeing probe 1's results, to test N6. It is a new scenario, not a re-selection.
   - No product, parameter or model variants. No held-out data. Scenarios were chosen from the owner text (catalogue
     §3.4 holder, §8.3 steps 2/7, F1).
   - Lineage: this single session, reusing the author's fixture module. Earlier agents' trials are not recounted, and
     their full history is unknown, so no project-wide count is claimed.
4. **Tensions, for upholding SC-7BI-BUILD-GATE-1** (the SC concerns D3/D4 authority, not D1/D2 scientific authority):
   - **Searched:** the gate-lift plan (R25/rev 141, rev 189/190, rev 208, L10 row); the stakeholder record (items
     30/31, 142, 143, SD-229/230/234); the register (§4.3 row, l.388, §5.2-§5.6); the Phase F plan (5b, c9c937d6,
     F121, REF_TARGET) and its exit evidence; the Phase G plan step 12; the L9d, L9g, 7b-i and 7b-iv drafts; the
     Manual review records (grep); the code.
   - **Found:** item 142's acceptance of L9d's T9 gate half as an L10 disclosure; rev 208's N4 carry to L10; rev
     141's pinned REJECT salvage (B4); L9g's SC-7b-iv-2 on catalogue §19.5's fresh-gate wording for re-application
     (7b-iv, tangential). Each is recorded in its owner file. Asserters are the plan authors as recorded, and for item
     142 the author's D4 call accepted by the stakeholder, as recorded.
   - **Could not reach:** the real ledger, `/tmp` records, native issues, and private conversations.
