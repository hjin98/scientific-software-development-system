# Cross-family check of the Phase G 7b-0 detailing draft at `844def0f`

Governing SSDP **7.2.1** (from the brief and the draft's front matter). Reviewer: Claude (Anthropic, Claude-family
AI, Claude Opus 5.5). I am the cross-family independent reviewer of a GPT-family draft (Codex, which reports itself
as GPT-6 with no verifiable suffix). This check follows the `software-design` Review contract. It is decision
support. It accepts nothing and answers no stakeholder question. I launched no subagents. I edited nothing tracked.
There was no push, no network access and no real ledger.

| Item | Identity (verified) |
|---|---|
| Candidate | local `codex/7b0-detailing` at `844def0f7951…`, parent `bc9b8dc7` (plan rev 210) |
| Only change | new `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md`, 471 lines, blob `bd668c15…` (matches the report); `git diff --check` clean |
| Bundle | `codex-7b0.bundle` verifies okay; head `844def0f`; requires `bc9b8dc7` |
| Owner blobs at `bc9b8dc7` | Manual `38f75696`, catalogue `90bf3eae`, register `d08bc4b1`, GL `abcbd400`, SD record `3e6d6872`, batch 12 `7954f2b2`, 7b-i `1f1a5bb8`: all match draft §2 |
| Code read at `bc9b8dc7` (the working tree) | `admission/engine.py` (`c66f1c6d`): `_ACCEPTED`, `_BOUNDARY_KINDS` l.2030, `_shape`, `supported_target`, `gated`, `shadow_boundary`, salvage; `admission/legality.py` `codes`, `_unsettled_codes`, `_frame_codes`; `ledger/schema.py` gate target and fields, l.189/488-491/790; `derivation/support.py` `qualified`, `gterm`, `eligible_gate_decisions`; `derivation/workflow.py` `eligible_judges`; `derivation/state.py` `NEVER_PROVISIONAL`; `tests/ssds/test_gate_lift_l8e.py` `TheSalvageExclusion` |

**Verdict: NO-PASS.** There are three blockers. Each can be repaired in the text, but B1 first needs an owner's
answer. Most of the draft is sound and carefully bounded: activation and F1, the subject triple, holder handling
with no independence requirement, the further-gate exemption, revision-first for ACCEPT only, `NOT_SETTLED` scope,
the honest P cap, the untouched `missing_records` source, the L8e regression and the L10/G3 carry. Notes N5 list
what I confirmed.

## SERIOUS CHALLENGE

None new. The draft carries SC-GP-R1 correctly as open, with SD-255 commissioning its source but not closing it.
None of the blockers below is a defect in accepted D3. Each is a place where the draft goes beyond its authority
without an owner's decision.

## Blockers

**B1 (high: authority). Slice 2Q builds batch 12's unchosen option C70 D, and the draft says no question arises.**
- **Owner text.**
  - Batch 12 S-31 (`GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` l.2908) recommends option A as "a typed
    `missing_records` result slot, with a reviewed source/projection contract **before positive gating**".
  - Option D in the same table (l.2925) is a separate alternative: "QUALIFIED-only interim: build only structurally
    valid QUALIFIED ACCEPT and valid REJECT; disclose the unavailable classifier."
  - SD-255 chose option A, not D. The corrected digest the stakeholder decided on lists D as a separate option and
    adds "A further review follows before any build" (batch-12 check, C70).
  - SD-257 says SD-255's design and 7b-0 "run in parallel". It does not say that 7b-0's positive path lands before
    the source.
- **Defect.**
  - 2Q admits passing QUALIFIED `ACCEPT` on `/4` before batch 13's source and projection contract is reviewed,
    accepted and built. That is option D's content, adopted on top of A.
  - The draft never names it as D, and it records "C-7b0 questions: none" (§6).
  - Its own text concedes that 2Q unblocks zero required gate-discharge cells. It also adds a permanent second core
    format (`/1`, "read support retained") solely to carry this interim.
  - The handoff told the author to build "the QUALIFIED path now". So this comes from the coordinator's reading,
    not from the author exceeding scope. It still needs an owner, because the stakeholder decided between A and D.
- **Scenario.** At 2Q, a `/4` fixture admits a holder's QUALIFIED ACCEPT on a core whose `missing_records` is
  `UNIMPLEMENTED`. That is positive gating before the reviewed source contract that option A put first. G01Q, G05
  and G08-G15's "applicable halves" then become accepted receipts for an interim nobody chose.
- **Repair (either one).**
  - (a) Put **C-7b0-1** to the stakeholder: "Authorize C70 D's QUALIFIED-only positive path on `/4` as an interim
    beside A?" State its costs: no discharge cell, a permanent `/1` read path, and receipts that must be rebound
    after 2U.
  - (b) Fold 2Q into 2U, so positive admission (both Q and U) starts only after batch 13 is accepted and built.
    Slice 1 keeps the refusal and REJECT halves.
  - Under (b), say whether the REJECT-only slice still needs a frozen `/1` core format, since SD-258 requires only
    that the core is present. See B3.

**B2 (high: invented Admission check). R3's freshness refusal of ACCEPT has no owner, and it contradicts SD-35.**
- **Owner text.**
  - Catalogue §4.3 `GATE_DECISION` row (l.599): `identity` on every other shown record "so the core stays exact
    while only the support the decision relies on can make it non-current (SD-35). Being shown is not being relied
    on: no displayed record's currency, and no challenge-tier record, enters the decision's `current`".
  - Manual §4.1/§4.3 (stakeholder record item 31).
  - Manual §8.3 step 6 checks currency of basis entries only.
  - Manual §16.6 lists Admission's gate refusals exhaustively: INADEQUATE ACCEPT; UNQUALIFIED ACCEPT on the listed
    exclusions; a NATIVE D1/D2 ACCEPT without a counting record.
  - Catalogue §8.4 (l.1221): every `OBLIGATION_*` member list is closed per schema version.
- **Defect.**
  - R3 has Admission compare the "decision-bearing projection at showing versus held state" and require "a fresh
    showing/signature" when adverse/state rows, source disclosures, prior decisions or revision rows differ.
    G10's expected value pins this ("New relevant adverse/source fact demands new showing for ACCEPT").
  - The R4 mapping then reuses `OBLIGATION_PREDICATE_UNMET`, whose existing meaning is a claimed discharge that
    fails (`legality.py` l.150-156), for this new ground.
  - No owner makes a moved head a reason to refuse an ACCEPT that is exact for its named rendering head and whose
    basis is current.
  - The cases the rule targets are already handled by the owners:
    - a failing required premise yields `STALE_BASIS` through its `record` entry;
    - a new standing REJECT vetoes, "admitted before or after it" (§5.10 (d));
    - new dispute or staleness affects evidence and discharge (§5.5, §10.4);
    - later missing-record facts belong to batch 13.
  - The rule also clashes with the draft's own G06 ("open nonblocking challenge in identity do not stale it").
- **Scenario.** A holder renders the brief at head 12 and signs ACCEPT. Before submission, an agent's routine report
  or nonblocking challenge on the subject is admitted. It enters `disclosures` or `adverse_and_states`, so the
  projection differs and the ACCEPT is refused `OBLIGATION_PREDICATE_UNMET`. Repeating this stalls the gate
  indefinitely through records the Manual deliberately keeps out of the decision's support. The holder is told
  that a "predicate" is unmet when none is.
- **Repair.**
  - Keep exact reconstruction at the core's named qualified rendering head/frame (owned by "the exact evidence core
    shown" and §16.6's deterministic projection) plus ordinary step-6 currency. Drop the held-head comparison and
    G10's fresh-showing value.
  - Alternatively, if the author thinks freshness is needed, route it to Stage S as a new row before build. The
    same applies to the code choice for the §16.6 UNQUALIFIED exclusion, which is owned but whose
    `OBLIGATION_PREDICATE_UNMET` reuse needs its owner (the draft itself flags this, R4 last paragraph).

**B3 (medium: salvage narrowing beyond SD-258). The REJECT own-check set exceeds SD-258's validity and conflicts with
the parallel repair.**
- **Owner text.**
  - SD-258: salvage admits only a valid REJECT, "(the gate exists, the decider is its holder, the retained core is
    present)".
  - GL rev 141 (l.5983) and R25 (l.1055-1058): changing what is salvaged "would … need the stakeholder".
  - Manual §8.3 step 6: "provided they pass their own checks".
  - The parallel `codex/b12-repairs` handoff implements exactly SD-258's three conditions
    (`scratch-l9-2026-11-20/b12-repairs/CODEX-HANDOFF-B12-REPAIRS.md` item 3).
- **Defect.**
  - Slice 1 (R3, R4, G02, G12, G17) refuses a `/4` REJECT on further grounds:
    - core reconstruction mismatch (`REF_OBJECT`);
    - an unretained qualification receipt;
    - `BASIS_MINIMUM` on the historical core's `record`/`standing`/`identity` set;
    - frame and revision reference checks.
  - Each is arguably a §8.3 "own check", but none is in SD-258's list, and the stakeholder's permission was given
    for that list.
  - The draft says "integrate SD-258's validator … do not build a second". That leaves unstated that the build
    would then narrow what SD-258's build keeps, which would change that repair's expected values a second time.
  - Refusing an adverse record is the never-lost failure direction: a lost veto. N6's lesson was that a different
    route to the same loss needs the same care.
- **Scenario.** On `/4`, after the SD-258 build, a policy holder's REJECT with a retained core object is admitted
  and vetoes. After 7b-0 slice 1, the same REJECT is refused if:
  - its core is not byte-for-byte the projection;
  - its basis lacks a `standing` entry on a counting assessment that its core showed;
  - its qualification receipt is not retained.
  The gate returns from REFUSED to OPEN.
- **Repair.**
  - In R4, list each REJECT refusal ground beyond SD-258's three, with its owner, and state that it changes the
    SD-258 build's expected behaviour on `/4`.
  - Then either obtain confirmation (it can share C-7b0-1's round) that SD-258's "valid" means every §8.3 own check
    including these, or limit slice 1's REJECT refusals to SD-258's three plus checks that today's never-lost path
    already applies.
  - Add a G17 control: a holder REJECT made through the real `decide` path keeps its veto across a renderer/reader
    code change that leaves the format unchanged.

## Notes

- **N1 (QUALIFIED references).**
  - "QUALIFIED with references to the qualifying records" (catalogue l.496) supports a nonempty list.
  - R5 scopes the rule to ACCEPT, but G05 does not. Make them agree.
  - Name its step and code. Today the schema has `qualifying` optional (`schema.py` l.488-491), so a new
    cross-field rule at step 1 must be `/4`-only, or `/1`-`/3` salvage changes.
  - Add the negative for a qualifying record co-submitted in the same request, which the shown core cannot contain.
- **N2 (cell accounting).**
  - G08 at 2Q already exercises "return to old bytes … excludes old-run positive gate". That is the property behind
    7a slice-4 N4 ("T9's earlier-run gate check", GL l.7331).
  - G16 nevertheless places 7a N4 and L9d T9's gate half at 2U/3.
  - Account per subcell which slice can close each, conditional on B1's answer. Do not move the whole row.
- **N3 (wording).** R2 says "Freeze format /1 now", but its row adapters are "checked … before slice 0 freezes".
  Say slice 0. If B1(b) is taken, reconsider whether `/1` is needed at all.
- **N4 (missing negatives).**
  - A holder removed from `gate_holders` after admission: `Support.eligible_gate_decisions` reads current policy, so
    the ACCEPT becomes ineligible, while the REJECT keeps vetoing by existence (§5.10 (d)).
  - A gate undeclared in policy after a REJECT was admitted.
  - The `/4` `decide` path filling the minimum, against a hand-built request that omits it.
- **N5 (confirmations; owner text checked).**
  - **Activation and F1.** `/4` only (SD-259, SD-229), with no `/5`. The kind and shape are added after
    `_BOUNDARY_KINDS` (l.2030), so `shadow_boundary` keeps refusing both outcomes.
  - **Target shape.** The `{gate, subject, core}` target is matched by no existing `_shape` entry, because
    `subject` is a nested triple.
  - **No arbitrary-human default.** Owners: catalogue l.496 "authenticated gate holder"; Manual §5.10 (f) "holders
    policy fixes"; `Workflow.eligible_judges` returns `()` when there are none. The draft also forbids changing
    `Support`'s global `None` fallback.
  - **No independence for gate holders.** Manual §5.10 (f); catalogue l.847.
  - **Supersession.** Author or owner only, on gate and triple in any run (catalogue l.863).
  - **Further-gate exemption.** §8.3 step 7 ("except … a further gate decision"), and it is coded in
    `_frame_codes`.
  - **Revision-first ACCEPT only (N6).** `_frame_codes` runs only for passing records.
  - **`NOT_SETTLED`.** It applies only to non-never-lost decisions (`Legality.codes` returns first for never-lost;
    R84).
  - **Every counting assessment as `standing`.** This conjunction is catalogue l.599's.
  - **QUALIFIED cap and discharge.** The P cap holds, and `GATE` is in `NEVER_PROVISIONAL`. So the statement that
    2Q unblocks zero required gate-discharge cells is accurate.
  - **No invented missing-record schema.** `/1` carries a tagged `UNIMPLEMENTED`, and `/2` is imported from batch 13.
  - **Run field.** "Run is a projection, not a field" agrees with Phase E E19.
  - **L8e regression.** The named test's fixture is on `ssds-rules/1`: `GenesisSpec.system` defaults to
    `SYSTEM_RULESET`, and the fixture sets no override. So "preserve on the old system, add the `/4` twin" is right.
  - **Parallel work.** The draft does not duplicate `codex/7b-i-s23`, which touches `integration_codes`; slice 3
    binds it.
  - **Consumers.** The consumer rows and the L10/G3 carry match SD-257 and §31.1.
  - **Accounting.** Proposal-check B3 (slice ownership), B4 (pinned test) and N5 (group-3 accounting row) are
    applied.

## Executed evidence

- Identity checks: bundle verify (okay), head and prerequisite, draft blob, owner blobs at the base, and
  `git diff --check` (clean).
- One read-only probe after `cat /proc/loadavg` = `7.43 9.01 11.06`, one process, from `orchestrator/` with
  `PYTHONPATH=src:.` and `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. It is
  `review/probe_fixture_system.py`, SHA-256 `719dde03…7ee78`. It set up `TheSalvageExclusion`'s fixture; its
  attribute path to the genesis failed, so it is inconclusive. The fixture's `/1` system rests on reading
  `GenesisSpec` (`genesis.py` l.211) and `test_admission_genesis.py` l.94-99. No log was kept beyond the output
  quoted here.
- No SSDS, protocol or package suite, no mutants. Nothing was built. The draft changes no executable.

## Not examined

- The contents of `codex/b12-repairs` beyond its handoff, of `codex/7b-i-s23`, and of `codex/stage-s-batch-13`.
  None of them is in this base.
- The real ledger, `/tmp` records and native issues.
- Codex's 7b0 log, beyond the report.
- The draft's PEM HAS. I took its resolution as the author's record; PEM stayed cold here.
- Whether every reader the R2 rows name exists with a version-pinned structured result. This is slice 0's
  obligation.
- 7b-ii/iii/iv and L9g rows, beyond the draft's citations.

## Required answers

1. **Material findings.** B1-B3 and N1-N4 above. No new Serious Challenge and no scientific finding. I launched no
   tools or agents beyond the one probe.
2. **Realized results or gate evidence.** None produced. I reviewed an engineering detailing draft and ran one
   read-only fixture-setup probe; there were no scientific results and no human gate evidence.
   - Null envelope: I examined the owner text, the code and the documents listed above. Materially unexamined are
     the areas under "Not examined".
   - Materiality basis: could the finding grant unauthorized support, lose a valid veto, misstate what a holder saw,
     enact an unchosen stakeholder option, or falsely close a gate cell?
3. **Variants.** One probe script, run twice: the second run changed its attribute lookup after the first failed.
   It is one scenario with no selection among results and no held-out data. There were no product, analysis,
   pipeline or parameter variants. Lineage: this single session; the author's and earlier reviewers' trials are not
   recounted.
