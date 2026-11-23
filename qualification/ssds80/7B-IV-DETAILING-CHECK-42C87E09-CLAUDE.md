# Cross-family check of the 7b-iv detailing draft at `42c87e09`

Governing SSDP **7.2.1**. Claude-family (Anthropic) independent reviewer under the `software-design` Review contract.
The repository was read only. The only files written are this review and the probe under `review-7b-iv/`.

**Candidate.** `workplans/active/SSDS-8.0-G2-7B-IV-DETAILING-DRAFT.md`, blob `576efcef`, added at `42c87e09` on local
`codex/7b-iv-detailing` (Codex Astra, GPT family). `git diff --stat f4c90405 42c87e09` touches only that file, and
`git diff --check` is clean. The bundle `codex-7b-iv.bundle` heads `42c87e09`. Code and semantic baseline `de7ed2e0`.
Every owner-table blob in the draft matches `42c87e09`: Manual `38f75696`, catalogue `90bf3eae`, register `d08bc4b1`,
GL `843b5439`, PG `b44f903e`, record `6494a6f8`, 7a `4f931163`, 7b-i `a0cff120`, 7b-ii `83fbe311`, 7b-iii `7974a70c`,
survey B `6fac10e9`.

**Authority reconstructed from (at `42c87e09`, Manual and catalogue equal to `de7ed2e0`):**
- Manual §1.6, §5.2, §5.5, §7.4-§7.6, §10.2-§10.4, §19.1-§19.7, §22.1-§22.3 and §32.2.
- Catalogue §7.4-§7.6, §8.3 step 4 (b), §10.2's trigger table and run currency, §19.5 and §22.2-§22.3.
- Register revision-10 §19 rows (S-27 and W3).
- Record items 15 and 141 (SD-227 to SD-232), SD-168, SD-170, SD-177 and SD-204.
- Stage S round S-26 and S-27.
- The lineage of the fence sentence: the f03b15e Review's N3 and repair `63ddf917`.
- G2 S4 finding index rows for f03b15e and 63ddf91.
- Survey B: B9-G16, G17 and G20, and the part list.
- GL §4.11 rows 7b-i to 7b-iv and L9g. PG step 7b, f22b4dc N5 and 362af9f N6.
- 7a-R1/R2 and T7. 7b-i-R4 and R6. The 7b-ii and 7b-iii checks.
- Code at `de7ed2e0`: `admission/engine.py` `integration_frame` and `pending_codes`; `derivation/items.py`
  `candidate_end`; `derivation/workflow.py` `_subject_obligations`; `derivation/runs.py`;
  `derivation/structural.py` `_freeze`; `admission/legality.py` `NOT_SETTLED` and `OBLIGATION_DISCHARGED`;
  `PublicationWaiting`.
- Models `cases_gl_cutover.py` and `cases_s5_14_25.py`.

## Verdicts on the SERIOUS CHALLENGEs the draft raises

### SC-7b-iv-1 / C-7b-iv-1: **UPHELD**, as a genuine narrow ambiguity in accepted D3 text. Recommendation sound, scope too narrow (B1)

**The owner text.**
- Manual §19.5: "A cutover whose carrier is then fenced or overtaken leaves the subject `NATIVE` on legacy bytes and
  invalid until re-applied as a new enactment or rolled back (§32.2)". §32.2 repeats it.
- Catalogue §19.5: "... leaves `s` `NATIVE` (mode is ledger state) while the tree returns to the legacy bytes; `s` is
  then invalid in its native tenure (fail-closed), and the human either re-applies ... or records a rollback".

**What I verified against the ordinary owners.**
- §5.5's validity reads the exact current triple in the tenure.
- §1.6: a content change ends no tenure, and mode is "derived from records, never from fields in unit content". So a
  fence that restores an old manifest creates no mode quarantine for a subject.
- §7.6 rule 4: `bind(j)` survives.
- §10.2: a run changes only with the revision.

Together these give `valid(s)=T` for a subject whose revision the fenced carrier did not change. Probe P1 shows this
on the baseline owners (manufactured `/1`, not a cutover).

The scenario is reachable whichever way SD-232 (d) is read:
- under the repaired 7b-i-R4 unchanged-revision reading;
- under the narrower "unchanged tree" wording, through a `(s, r, r)` MIGRATION equivalence.

So the Challenge does not depend on the proposed 7b-i reading.

**Genuine, or a misreading D4 can resolve?** Genuine, and narrow.

The lineage shows the sentence began as a disclosure of a derived consequence:
- the f03b15e Review's N3: "the tree returns to the legacy bytes. `s` is visibly invalid there, so this fails closed";
- repair `63ddf917` cites "f03b15e N3".

It presupposes that the carrier changed `s`'s bytes. The literal text is still universal ("invalid until"), and it
names only two exits. Validity is a D3 predicate (§5.5), so either D4 choice silently decides D3 behaviour:
- adding a veto or latch;
- reading the sentence as a conditional consequence.

**Earliest owner.** Manual §19.5/§32.2, with catalogue §19.5 as its mechanism text.

**Does an existing decision settle it?** No. These do not: SD-168, SD-170, SD-177 and SD-204 (fence decisions),
SD-227 to SD-232, S-26/S-27, and the f03b15e/63ddf91 index rows (both "COST"/"CLOSED-ARCH" disclosures). No model
case covers a fenced cutover.

**Recommendation.** Option 1 (invalidity follows ordinary validity, run and quarantine) matches the sentence's own
lineage and keeps one validity owner. It is sound. The draft should cite f03b15e N3 / `63ddf917` so the owner sees
that lineage (N1). B1 shows the question is broader than the unchanged-subject case. The recommendation must say what
it implies for the changed-subject case too.

**Fail-closed until answered?** At the acceptance level, yes:
- T12 is not a positive row;
- no veto is built;
- dependent closure is unqualified.

At the product level it is not fail-closed in the literal sense. Ordinary derivation realises option 1's behaviour in
the fixture product, confined by F1. That is acceptable only if it is disclosed as such (N4).

### SC-7b-iv-2 / C-7b-iv-2: **UPHELD**, as a genuine tension inside the accepted mechanism text. Recommendation sound; owner locator imprecise (N2)

**The owner text.**
- Catalogue §19.5: "the human either re-applies the carrier as a new enactment with fresh acceptance and gate".
- In the same paragraph: "A re-application is an ordinary `NATIVE` change, so conditions 1-6 are not re-checked".
- The Manual's general rule makes freshness after a fence or overtake explicit only for D1/D2. §22.2: "every `NATIVE`
  D1/D2 subject the admission changed gets a new run, with its own revising review, acceptance and gate". §22.3 says
  the same for the fence.
- The run design is deliberately D1/D2-only: §10.2, catalogue §10.2's "Currency [SD-22]" ("A revert ... starts a new
  run"), and record item 15. For D3/D4, byte identity lets a record become current again (§5.5 early cutoff).

**What I verified.**
- A fence or a re-application ends no tenure.
- `j1` stays in `ACC` with `bind(j1)=k`.
- `ACCEPT(s)` for D3/D4 is derived only for "a subject without a valid acceptance" (`workflow.py:856-878`).
- So an ordinary D3/D4 re-application that restores the exact triple is valid through `j1`, and no fresh `ACCEPT` or
  `GATE` is derived.

Probe P2 shows this on the baseline owners. A D3 acceptance of `s1` is current again after a return to `s0` and a new
enactment restoring `s1`, in the same tenure.

**Genuine, or a misreading?** Genuine. The literal "fresh" for D3/D4 cannot come from the "ordinary `NATIVE` change"
the same paragraph prescribes. Implementing it needs an epoch, reset or filter that no D3 text defines. Dropping it is
a meaning change.

**Bearing decision, not cited by the draft (N2).** Stage S S-26 point 3 quotes this exact sentence. It reads its
"gate" as "the native subject's ordinary gate", and SD-230 adopts that ("the cutover gate" read as the native
subject's ordinary gates). That settles the gate half towards ordinary admissibility. It does not settle "fresh". So
the Challenge stands, narrowed to the acceptance (and the freshness of the gate), and option 1 is consistent with
SD-230.

**Earliest owner.** The catalogue §19.5 sentence, read against Manual §19.5, §22.2 and §10.2. Option 1 needs only a
catalogue/register correction. Option 2 needs a D3 (Manual §10.2/§19.5) amendment. The draft names "Manual D3 §19.5"
as earliest owner, which is imprecise (N2).

**Fail-closed until answered?** Yes at the acceptance level: T14/T15's D3/D4 freshness legs are owner-blocked, and
nothing is deleted or rebound. N4 applies as above.

## SERIOUS CHALLENGE of my own

None. Finding F-R1 below (the challenge freeze on a cutover) is routed to 7a/7b-i as a reconciliation item, not a
Challenge: §8.3 step 4 (b) is clear, and what is missing is its application.

## Blockers

### B1: the changed-subject trajectory silently adopts SC-1's contested reading. A third exit, native acceptance of the returned legacy bytes, is left undisclosed (R5 ¶2, SC-2 bullet 2, T9, T10, T17)

**Draft.**
- R5: "restore pre-cutover bytes: native mode and tenure `k` persist, but `j` targets the lost native revision. **With
  no other qualifying native acceptance**, `valid(s)=F`."
- SC-2: "A fence returns r0 ... **With no native acceptance of r0** it is invalid, exactly as §19.5 says."
- T9: "missing exact native acceptance ⇒ valid F".

**Owner text.**
- Manual §19.5 and §32.2: "invalid **until** re-applied as a new enactment or rolled back". There are two exits.
- Catalogue §19.5 likewise names only "re-applies ... or records a rollback".

**Code at `de7ed2e0`.**
- `Workflow._subject_obligations` derives `ACCEPT(s)` on the current triple for every `NATIVE` subject without a
  valid acceptance. For D1/D2 it also derives `GATE` and the revising review on the new run.
- §32.2's "fence-induced D1/D2 re-gating" is exactly this ordinary behaviour after a fence.

**Scenario.**
1. Signed `/4` fixture. D3 subject `s` is `LEGACY(p)` at `r0`. A carrier changes it to `r1` with a MIGRATION
   equivalence `r0`→`r1` and prospective `j1`, and integrates at `k`.
2. Another incarnation fences it. Settlement follows, and the human keeps the fence.
3. Ordinary derivation: `s` is `NATIVE` at `r0` with no valid acceptance, so `ACCEPT(s)` on `(s, σ, r0)` is derived
   and dispatched to a reviewer.
4. A passing native `ACCEPTANCE` of `r0` is admitted. Then `valid(s)=T` in tenure `k`, with neither a
   re-application nor a rollback.

Probe P3 reproduces steps 3-4 on the baseline owners: `ACCEPT` derived on the returned triple, `valid` `F`→`T`, and
tenure unchanged. It uses a manufactured `/1` fence, not a cutover. Under the literal text `s` stays invalid and,
arguably, the obligation should not be dispatched.

The draft's R5 and T9 wording ("with no other qualifying native acceptance") presupposes the ordinary reading. That
is the same reading SC-7b-iv-1 says D4 may not adopt silently for the unchanged-subject case. A builder following R5
and T9 will build it and so decide the literal-versus-ordinary question for the main B9-G17 trajectory by default. A
D1/D2 subject goes further: the fence run derives `REVIEW(s, r0)`, `ACCEPT` and `GATE`, and answering them gives the
same third exit.

**Required.**
- State the third exit explicitly and put it under C-7b-iv-1, or under a separate C-7b-iv-3 with the same owner, with
  options and a recommendation. C1's recommended option implies that the exit exists, and the stakeholder should see
  that.
- Keep the changed-subject rows whose expected values do not depend on the answer:
  - mode and tenure retained;
  - `valid(s)=F` immediately after the fence with no acceptance of `r0`;
  - the D1/D2 fence run.
- Mark as owner-blocked, like T12, the legs that depend on it:
  - `ACCEPT(s)`/`GATE`/revising-review derivation and dispatch on the returned triple;
  - validity after a native acceptance of the returned bytes, under keep-fence (T17) and under reapply-pending (T9,
    T10).
- Add that row to the test table and to the L10 payload.
- Rephrase SC-2 bullet 2 and R5 so that neither asserts the conditional reading as settled.

No code is needed.

## Reconciliation items with the 7b-ii/7b-iii repair (not 7b-iv blockers)

- **RC1 (7b-iii B2, tenure versus continuous stay).**
  - R7's rollback leg ("A subject whose current tenure lacks its own eligible cutover (including ... an intervening
    scope change) is refused per 7b-iii-R3"), T16 and the L10 "current-tenure versus unit-stay asymmetry" all rely on
    7b-iii-R3's literal tenure reading.
  - Rebind them to the repaired reading or question once it lands. The repair log shows a new provisional
    subject-tenure question.
  - R4's unit "current contiguous native stay" is unaffected.
  - T1 avoids scope changes, so its expected values hold under either option. It should say so.
- **RC2 (7b-iii B3, challenge freeze; widened, see F-R1).**
  - T16's rollback-after-fence leg must consume the freeze reading the repair adopts.
  - The re-cutover (R3 and T5) is also a signature change under catalogue §8.3 step 4 (b) ("No change to the
    signature ... of any subject ... while its current revision carries an unresolved blocking challenge ... or is
    `REVOKED`"; mode is in the signature, Manual §1.6).
  - 7b-iv lists no freeze among the re-cutover's requirements and has no freeze row. Add them once the owner reading
    exists.
- **RC3 (7b-ii B1).**
  - R8 table row "Unit crossing has no record | Integration `STRUCT_MODE_MIXED`; never permission or a rollback
    wait" inherits 7b-ii's contested mapping.
  - After the repair, split it by direction:
    - a legal crossing into `NATIVE` with no record takes the repaired code (the L8k reading: a non-merit wait);
    - a move out of `NATIVE` with no record stays `STRUCT_MODE_MIXED` (GL 7b-iii row).
  - T7's second unit cutover follows the same split.
- **RC4 (7b-ii B2).** R4 and T7's second unit cutover rely on the unit record's integration predicate. Consume the
  repaired choice: L8k `_current_approval` with settledness, `cont` and compromise cutoff, or 7b-i-R7's test. If (a),
  add T7 controls for a later compromise and a loss boundary between the two cutovers.
- **RC5 (7b-iii B1, mixed-origin interim).** R4 and T7 say mixed-origin whole-subject rollback "is not used to
  manufacture an eligible second stay". Once 7b-iii specifies its interim `ENACTMENT_ROLLBACK` guard, T16 and T7
  should assert it on the rollback-then-re-cutover route rather than just exclude it.
- **F-R1 (routed to 7a/7b-i; found here).**
  - Neither the accepted 7a draft nor the repaired 7b-i states that a subject's cutover is frozen by §8.3 step 4 (b).
    `grep` finds no freeze, `BLOCKED`/`REVOKED`-source or step 4 (b) reference in either.
  - At `de7ed2e0`, `structural._freeze` compares declarations (members, shape, held regions, inherited modes) and
    would not see a records-only mode change.
  - For a changed-revision cutover `r0`→`r1` with `r0` under an unresolved blocking challenge, condition 3's
    acceptance of `r1` can be current. Nothing named in 7a or 7b-i refuses the signature change.
  - Route it to the 7b-i owner, with 7b-iii's B3, as one reading for every `NATIVE` mode transition. 7b-iv then
    consumes it (RC2).
  - I did not execute this. It is a documentary finding.

## Notes

- **N1.** Cite the sentence's lineage (f03b15e N3, repair `63ddf917`) in SC-1 and C1: it was a disclosure of a derived
  consequence written for the changed-bytes case.
- **N2.** In SC-2 and C2, cite S-26 point 3 and SD-230, which settle "gate" as ordinary gates. Name the catalogue
  §19.5 sentence as the earliest owner for option 1, and the Manual for option 2.
- **N3.** In SC-1, state that the counterexample also holds under the narrow SD-232 (d) wording, through a
  self-equivalence, so it does not depend on the proposed 7b-i-R4.
- **N4.** For both SCs (and B1), add to the L10 payload that the fixture product, without a guard, realises the
  ordinary reading. That is permissive relative to the literal text, and only F1 and the unqualified rows confine it.
- **N5 (missing control, T4).**
  - Add a row for a carrier pending across `k1` to `kb`: an earlier result, its own frame acceptance recorded while
    `s` was `NATIVE` in tenure `k1`, and its cutover record admitted after the rollback.
  - Whether that acceptance can count for `k2` turns on §1.6 ("Acceptance belongs to a tenure") together with §7.6
    rule 4.
  - State the expected value at its owner. A control recorded after `kb` counts.
  - If the owners do not settle it, it is a question.
  - R2 and T4 cover only a foreign pending witness, not the pending carrier itself becoming the re-cutover carrier.
- **N6.** R6's "Reapplication realigns ... no second unit record" depends on the crossing being computed against
  effective structure, not the quarantined observed manifest. The draft hedges correctly ("must exhibit the actual
  supported route or record its exact blocking owner"). Keep that hedge in T14's unit leg as a blocking condition, not
  a positive expectation.

## Examined with no finding

- **R1, R2, re-cutover identity.** The new task, enactment and run are right: `bind(j1)=k1`; `l0` and `j1` stay out
  of `ACC` at `k2`; the run id format is `(s, "enactment:"+e)` (`runs.py:71`).
- **Old enactment refused.** `OBLIGATION_REENACTED` at `integration_frame` (`engine.py:2343-2346`) for fenced and
  overtaken ones; P1 reproduces it.
- **No-revival route for a losing carrier.**
  - `candidate_end` scans every admitted position from the result on and latches the first `3a no frame
    (ill-formed)` (`items.py:247-264`). A later restoration of `LEGACY(p)` cannot revive the carrier.
  - `pending_codes` then gives non-merit `OBLIGATION_PREDICATE_UNMET` (`engine.py:2361-2387`).
  - This depends on 7a's source-mode clause in `frame_at`, which the draft states.
- **R3.** Condition-by-condition reuse limits: condition 1 through §19.3's triple and equivalence transport; condition
  2 the exact `Y2` endpoints; condition 3 its own enactment; condition 4 through 7b-i-R6's last promotion episode and
  `eligible_releases`; conditions 5 and 6 a fresh `c2` by the once-per-enactment rule. Consistent with the owners.
- **R4.** Unit round trips: actual source `L`, own release, `T`'s enlarged triple acceptance and scope tenures.
  Consistent, subject to RC1, RC3 and RC4.
- **R5.** Native governance survives lost publication. Mode and tenure are retained, `OVERTAKEN` keeps `C_n` and its
  records, the D1/D2 fence run is the fence entry, and missing ancestry stays `UNKNOWN`. The equal-commit boundary
  (T11) is right: an empty integration is `C_n=B_n` (SD-169) and cannot be fenced.
- **R6.** Fenced unit membership: effective `u`→`T` is retained, the old manifest is quarantined, no backward fold and
  no resurrected row. Consistent with §1.6 and §22.2.
- **R7 and R8.** `NOT_SETTLED`, `PublicationWaiting`, `OBLIGATION_DISCHARGED` and `AdmissionHalted` exist at the named
  boundaries. The NATIVE-to-NATIVE `SCHEMA_RECORD` value comes from accepted 7a (S-25 ordering, 7a T7). No new token
  is needed.
- **R9, fold, replay and checkpoints.** Original-prefix replay, cache invalidation, a semantic cache bump only on a
  semantic change, stage-bound receipts under 7a-R8, no historical `/4` stability claim. Sound.
- **R10, F1.** No real transition, the default opt-in empty, and shared-code regression owed. Sound.
- **Hand-back.**
  - L9g gets B9-G20, PG step 12, the A11 #10 mapping, the A10-R4 label and the revisits L8n N3, L8m onset, N5, N6
    and SD-209.
  - L9g's own C9-G11, C9-G13 to C9-G15 and A9-G27 are correctly not 7b-iv's.
  - f22b4dc N5 and 362af9f N6's `OVERTAKEN` form are mapped. Nothing is absorbed.
  - Survey B's L10 items SD-222/223 and §2.7 belong to the hand-back, not to 7b-iv.
  - L10 needs B1's row added.
- **Test table.** Expected values cite owners, not code, except as B1, RC1-RC5 and N5 note. The discriminating mutants
  are well chosen.

## Executed evidence

All under `scratch-l9-2026-11-20/7b-detailing/review-7b-iv/`. The product code is an exported copy of `de7ed2e0` in
the session temp directory (tree `18eff92b`). Runs were serial, after checking `/proc/loadavg` (`load-probe.txt`,
1-minute load 7.5-7.6).

| Artifact | Result | Limit |
|---|---|---|
| `probe-review.py` / `probe-review.log`, P1 | Codex's two fence histories reproduced: tenure retained, `valid` T, old request `OBLIGATION_REENACTED` | Manufactured native-genesis `/1`; no cutover |
| P2 | D3 `j1` on `s1` current again after return to `s0` and a new enactment restoring `s1`; same tenure; valid `0`→`2` | Ordinary return instead of a fence; D3 only |
| P3 | After a fence returns `s` to unaccepted bytes, `ACCEPT` is derived on the returned triple; a native acceptance makes it valid (`0`→`2`), tenure unchanged | Supports B1's mechanism; not a cutover or `/4` |
| `models-seeds.log` | `run_models.py --seeds` at `de7ed2e0`: OK, `cases_gl_cutover` 48 cases with 0 misses | A first attempt failed because the export lacked `qualification/ssds80/*.py`; rerun after a complete export; no semantic change |
| Git custody | Blobs, bundle head, single-file diff and whitespace checked | Custody only |

## What I did not examine

- The 7a, revision-11 and 7b-i to 7b-iii builds, which do not exist.
- Any `/4` cutover, rollback, fence or re-cutover trajectory. Every T1-T23 row is unexecuted.
- Real publisher, CAS and takeover timing.
- The full SSDS regression.
- Codex's clone and its logs beyond the probe files and report.
- The 7b-ii and 7b-iii drafts' full text: I used their checks and the passages 7b-iv cites.
- The interaction of keep-fence `DECLINE` with SD-40's drift re-dispatch for a cutover carrier.
- PEM, kept cold: first detailing, no project-history trigger.
- Real ledgers.
- The network.

## Verdict

**NO-PASS** on **B1**: a draft change or question, no code. SC-7b-iv-1 is upheld and must be widened per B1.
SC-7b-iv-2 is upheld. RC1-RC5 and F-R1 wait on the 7b-ii/7b-iii repair and the 7a/7b-i owner. N1-N6 are
non-blocking.

## Required answers

- **Material findings.**
  - Both raised Challenges are upheld as genuine narrow ambiguities, with lineage (f03b15e N3; S-26/SD-230) that
    supports their option 1.
  - B1: the changed-subject trajectory silently adopts the contested reading and leaves the native re-acceptance exit
    undisclosed. P3 confirms the mechanism on the baseline owners.
  - F-R1: the challenge freeze is not applied to cutovers in 7a or 7b-i. This is routed and not executed.
  - RC1-RC5: reconciliation items with the 7b-ii/iii repair.
  - N1-N6.
  - No scientific findings. No agents or other tools were launched beyond the probes listed.
- **Realized results or gate evidence.**
  - I ran and reviewed engineering diagnostics only: three manufactured `/1` histories (P1-P3) and the design-model
    seed suite.
  - No scientific results, and no G2/G3/G4 or gate evidence was prepared.
  - Null envelope, examined: the owner texts and lineage listed above, the named baseline code paths, the P1-P3
    histories, and the model suite (all pass).
  - Not examined: as "What I did not examine".
  - Materiality basis: whatever could change governance mode, tenure or validity, acceptance currency, integration
    permission, Dispatcher obligations, replay or F1.
- **Variants.**
  - One review probe script, run twice. The second run appended P3 after the first; P1 and P2 are unchanged and gave
    identical output, so that is three unique probe histories plus Codex's two reproduced, not six.
  - The model suite ran once successfully, after one failed launch caused by an incomplete export: an environment
    fix, not a selection.
  - No alternative analyses, parameters or held-out data. Selection was by owner-boundary discrimination.
  - No delegated or resumed work. Earlier 7b reviews are lineage, not re-run.
- **Tension search for the upheld SCs.**
  - **Searched:**
    - Manual, catalogue, register, the stakeholder record (full grep for fence, overtake, "legacy bytes",
      re-application and "fresh acceptance", plus SD-227 to SD-232, SD-168, SD-170, SD-177, SD-204 and item 15);
    - the Stage S round;
    - the G2 S4 finding index;
    - survey B;
    - Manual review records (f03b15e, 63ddf91, 362af9f);
    - `git log -S` on both sentences;
    - models (`grep` for fence and overtake in the cutover cases).
  - **Could not reach:** the session dialogs behind item 141's questions (cited only as the questions draft), scratch
    outside `7b-detailing/`, and Codex's clone beyond its probes.
  - **Found:**
    - f03b15e N3 (Claude-family Manual Review; status: disclosure added by `63ddf917`, recorded as COST in the S4
      index), which bears on SC-1's premise;
    - S-26 point 3 / SD-230 (stakeholder decision, item 141), which binds the "gate" reading for SC-2.
  - No recorded tension was previously raised against either sentence as a Challenge. Neither found record closes
    either Challenge.
