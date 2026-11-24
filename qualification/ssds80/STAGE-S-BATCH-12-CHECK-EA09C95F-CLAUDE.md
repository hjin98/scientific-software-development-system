# Cross-family check of proposed Stage S batch 12 at `ea09c95f`

Governing SSDP **7.2.1** (from the brief). Reviewer: Claude (Anthropic, Claude-family AI, Claude Opus 5.5),
the cross-family independent reviewer of a GPT-family draft (Codex Astra). This check follows the `software-design`
Review contract. It is decision support. It accepts nothing, and it does not answer any C-question. No subagents.
Nothing tracked was edited, and there was no push, no network access and no real ledger.

| Item | Identity (verified) |
|---|---|
| Candidate | local `codex/stage-s-batch-12` at `ea09c95f3fbe…`, parent `81874ed1` (plan rev 209, `claude/7b-detailing`) |
| Only change | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`, `M`, +337/-0; new blob `23f5212b…`; the original 247,258-byte prefix is byte-identical |
| Bundle | `codex-stage-s12.bundle` verifies okay, SHA-256 `e95c0fab…a7e809` (matches the report), requires `81874ed1`, head `ea09c95f` |
| Inputs read at `81874ed1` | Manual §§8.3, 10.5, 13.5, 16.6, 31.1; register §§5.5, 5.6; SD-196, SD-202, SD-228 to SD-230; GL rev 141 (L8e) and R25; 7b-i detailing (R11, the slice table, T16/T21, "No `/5`"); gate-producer check 741deb0e; 7b-i slice-1 check 5f1a7a0c; proposal 741deb0e §5; `engine.py` `_ACCEPTED`/`_BOUNDARY_KINDS`; `schema.py` `_GENERAL_TYPED`; `render.py` l.749-769 and l.1010-1018; `test_gate_lift_l8e.py` `TheSalvageExclusion`; `QUESTIONS-2026-11-23.md` Q2, Q8, Q9 |

**Verdict: NO-PASS as stakeholder decision support.** I found four text blockers and no Serious Challenge to the
batch itself. Most of the draft is accurate. SC-GP-R1's owner text is exact: Manual §16.6 l.1045/1051, §13.5's
slot vocabulary, `_GENERAL_TYPED`'s five typed slots, finding materiality at `schema.py:297`, and the fixed renderer
line at `render.py:769`. C70 D states the gate-producer check's B2 faithfully: QUALIFIED caps the gate at `P`, and
§10.5 means `GATE` never discharges provisionally, so D unblocks no positive gate discharge. C72 states the narrower
reading of SC-7BI-BUILD-GATE-1 faithfully: the six cutover conditions need no passing gate; what is blocked is the
gate step in T16/T21 and the guard removal that slice 2 orders after it; and R11's reading is left open for the
7b-i owner. The numbering continues the round: C69 was the last question, S-29 stays reserved and S-30 was batch 11.
The status line, the proposed owner-row deltas and all 14 documentary cases are labelled proposed. No model file
was added. The blockers concern which questions the stakeholder is actually asked, and with what consequences.

## SERIOUS CHALLENGE

None new. The draft correctly carries SC-GP-R1, SC-7BI-SLICE1-PLAN-MIN-1/C-7BI-1 and SC-7BI-BUILD-GATE-1 (narrowed)
as open, each at its owner.

## Blockers

**B1 (medium-high; C72, and C70's exit consequence). C72 asks Q8 again with the opposite recommendation, and the
consequences of its options are incomplete.**
- **Owner text.**
  - `QUESTIONS-2026-11-23.md` Q8 already puts this choice to the stakeholder: A is producer first; B is to proceed
    with disclosure **and** commission A's Stage S item in parallel. Q8 recommends B.
  - Register §5.6: "a needed behaviour with no row, returns to Stage S".
  - Register §5.5: G3 is decided on "each group's executed results at its real owners".
  - Manual §31.1: G3 needs "the program below executed against production owners", and "A missing required check is
    never a pass".
  - 7b-i slice table (l.581): slice 2 owns full T16/T21 before guard removal.
- **Defects.**
  1. The batch says "Q8's A/B choice remains open", but C72 *is* Q8 recommending A. It does not say so and does not
     reconcile the two recommendations. The stakeholder would get two answers for one decision.
  2. Option A omits its main cost: 7b-i slices 2-3 stay stopped for the whole chain. That chain is the answer to C70,
     then a Stage S row with design-model cases, then a Manual §13.5/§16.6 amendment, then reviewed 7b-0 detailing,
     the build and qualification.
  3. Option B omits that C70's source work can proceed in parallel, as Q8's B says. That omission makes A look like
     the only route that ends with a producer.
  4. Neither C70 nor C72 states the consequence for the G2 workplan's exit to G3.
     - On every C72 route, SC-GP-R1 is a needed behaviour with no row, so C70 must be answered and its row settled.
       Disclosing unexecuted cells cannot settle an unowned mechanism.
     - Under B, if no producer lands before the G3 package is assembled, the positive-gate cells are shown unexecuted
       and G3 cannot be met on them.
     - Under A, G2's package can include them.
- **Repair.**
  - Identify C72 with Q8, or explicitly replace Q8.
  - State A's stop cost and B's parallel route.
  - State the consequences for exit and G3 under each option.
  - Then either justify A against "B plus C70 commissioned in parallel", or change the recommendation. I recommend
    B plus C70 in parallel; see the digest.

**B2 (medium; C74). The activation identity is mis-framed against SD-229 and 7b-i's binding to `/4`.**
- **Owner text.**
  - SD-229: "Phase G steps 7a and 7b are carried by a new system ID at signed fixture genesis … earlier systems keep
    their refusals".
  - GL 7a-R1 (l.7454) names it `ssds-rules/4`.
  - 7b-i detailing l.188: "Continue exactly **`ssds-rules/4`** … No `/5`".
  - The check's route A places 7b-0 before 7b-i slice 2.
- **Defect.**
  - C74 A says "a new system/ruleset identity … The exact identity belongs to accepted detailing … Costs new fixture
    receipts". That leaves `/4` versus a further `/5` open.
  - If the stakeholder treats 7b-0 as part of step 7b, SD-229 already places it on `/4`. The question then reduces to
    confirming that placement.
  - A separate `/5` would leave 7b-i's post-cutover gate cells on `/4` permanently unexecutable, unless `/5` inherits
    all of `/4`. That contradicts 7b-i's "No `/5`".
  - The draft says neither.
  - C74 B, completing the existing systems prospectively, is a departure from SD-229's rule for this kind. It needs
    that re-decision, not only a compatibility contract.
- **Repair.**
  - Recast A as "on `/4` under SD-229, confirming 7b-0 is within step 7b".
  - List `/5` as a separate alternative with the consequence above.
  - Say that under A the pinned L8e expectation stays as it is for the system its fixture is built on. I did not
    examine which system that is. If it is `/4`, it flips. Under B, it flips.

**B3 (low; C71 B). Option B contradicts or leaves open SD-228's explicit key.**
- **Owner text.** SD-228: "`[domains.<D>] reconstruction_minimum`, one status token, absent meaning Manual §0.6's
  default". This holds for every `<D>`, and an explicit token replaces the default.
- **Defect.**
  - B's row says that outside D1-D4 "condition 1 is satisfied without a minimum or status".
  - It then says "Explicit outside-domain keys cannot secretly reimpose the waived condition; their status must be
    specified".
  - Read literally, the row would ignore an explicit key. That amends SD-228 without saying so. Otherwise the option
    is left incomplete.
- **Repair.**
  - B: with no key, condition 1 is not applicable outside D1-D4; an explicit key still replaces that, per SD-228. Or
    say that B amends SD-228.
  - Also state for C71, as the slice-1 check did, that no option reaches the real ledger: no production caller,
    `/4` fixture-only, and 7a-R8's guards are kept.

**B4 (low; C73). An owner-settled semantics is presented as an open choice.**
- **Owner text.**
  - Manual §8.3 step 6: never-lost records are admitted "provided they pass their own checks, and a never-lost record
    failing its own checks is recorded as refused".
  - Catalogue §3.4 / Manual §5.10(f): holders are fixed by policy.
  - GL rev 141 l.5983 and R25: changing what is salvaged "would … need the stakeholder".
- **Defect.**
  - C73 offers "repair valid-only salvage" against "defer". Valid-only salvage is already the Manual's rule. The
    current behaviour (GP-2) is a disclosed, fixture-only D4 nonconformance with §8.3 step 6.
  - What belongs to the stakeholder is R25's salvage-scope permission (it flips the pinned regression), the timing
    and the activation scope.
  - "Choose this even if C72 B/C" is unclear.
  - The draft does not say that the repair is independent of C70 and C72. A REJECT's validity needs the gate, a
    retained core and the holder, not the missing-record classification. Q8 recommended repairing now.
- **Repair.**
  - Frame C73 as permission and timing for conformance to §8.3 step 6.
  - State that it is independent of C70/C72.
  - State that B leaves the known nonconformance disclosed at L10.

## Notes

- **N1 (inspectability; C70's interim).**
  - The misleading line at `render.py:769` belongs to `Renderer.gate`, which `brief()` reaches for every `GATE`
    obligation.
  - The renderer module is imported by `core/service.py`, `core/api/v1.py` and `dispatcher/`. That is a production
    path by code reading.
  - I did not examine whether any gate brief is rendered from the real shadow ledger today.
  - The batch leaves the fix to "the authorized later implementation" and names no route. The fix does not depend on
    C70's option. An accurate line, such as "classification of missing records not implemented (SC-GP-R1); none can
    be shown; coverage unknown", conforms to §16.6's projection rule and to the inspectability doctrine.
  - It could be authorized with the next build. The digest offers it.
- **N2 (form).** Batch 11's revision 0 (`718d1bf4`) updated the file's front-matter `status`. Batch 12 does not.
  That is harmless for a proposal. Update it when the batch is recorded.
- **N3.** Answering C70 A commissions a Stage S row; it does not make the source buildable. Register §5.6 requires a
  design-model case first. The draft says this is a remaining closure obligation, which is correct. The digest says
  it plainly.
- **N4.** C74's operator inventory of historically admitted `GATE_DECISION` records is the same check as the second
  read-only script in Q2/Q8 (`sd-234/check-gate-decisions.py`). Cross-reference them so the stakeholder is not asked
  twice.
- **N5 (confirmations).**
  - S-33's slice correction matches the gate-producer check's B3.
  - The changed L8e expectation is named exactly, as the check's B4 asked: `TheSalvageExclusion.test_a_humans_gate_reject_in_a_rejected_request_is_still_salvaged`,
    undeclared gate `"g"`, synthetic core `D`, l.702-709. A valid-REJECT control is kept.
  - N6's rule that the revision-first check applies to ACCEPT only is preserved.
  - The domain-less `[domains.""]` and effective-domain defects are kept with their owners, not folded into C71 A.
  - F1 holds under C70 A: `TASK_RESULT` is not in `_BOUNDARY_KINDS` (engine l.2015-2030).

## Stakeholder digest: C70-C74 as they should be asked (corrected)

**C70: Where does the classification of missing records come from?**
- **The question.** A gate brief must list known missing records, each classified as one of: non-material,
  material uncertainty, blocker, provisional continuation, or prospective-retention trigger. An unqualified ACCEPT
  must be refused while a material-uncertainty or blocker entry stands. Nothing in the design produces these
  classifications. Which source should be designed?
- **Options.**
  - **A:** a new typed `missing_records` result slot.
  - **B:** a mapping from existing finding records. It cannot express the last two classes without a new field.
  - **C:** the gate holder classifies each gap in the gate decision, against an inventory shown first.
  - **D:** QUALIFIED-only meanwhile. This unblocks no gate discharge.
  - **E:** an unqualified ACCEPT with the check openly not implemented. The human carries the protection; not
    recommended.
- **Recommendation: A.** Your answer commissions the design: a Stage S row with model cases and a Manual §13.5/§16.6
  amendment. A further review follows before any build.
- **Consequences.**
  - Some answer here is needed before the G2 workplan's exit to G3, whatever you choose for C72.
  - F1 is unchanged under every option.
- **Meanwhile.**
  - No passing gate decision is admitted on any system.
  - Separately, you may authorize replacing the brief line that wrongly says "Admission classifies them" with an
    accurate "not implemented" statement at the next build.

**C71 (this is Q9): How does a plan or an evidence record meet cutover condition 1?**
- **The question.** Condition 1 compares the subject's reconstruction status with a per-domain minimum. Defaults
  exist only for D1-D4. What applies to `plan` (and to subjects with no domain) when policy sets no minimum?
- **Options.**
  - **A:** only by explicit policy opt-in. In practice the minimum is `OPAQUE`; with no minimum the condition fails.
  - **B:** with no minimum, condition 1 does not apply outside D1-D4. An explicit key still binds, as SD-228 says.
  - **C:** only D1-D4 subjects can be cut over. This reopens 7a's eligibility rule.
  - **D:** plans get a status and a D4-like default. This reopens the reconstruction owner.
- **Recommendation: A.**
- **Meanwhile.**
  - Such a cutover's condition 1 is unmet. That is built, at `bdcfd81a`.
  - 7a's guards stay.
  - Nothing reaches the real ledger.
  - The `[domains.""]` designation and the domains of evidence specifications and generated subjects stay with their
    own owners, whatever you answer.

**C72 (this is Q8's main question): Build the gate producer before 7b-i continues, or continue 7b-i and disclose?**
- **The question.** The cutover itself needs no passing gate. What needs one is the step in 7b-i's tests T16/T21
  where a D1/D2 subject's ordinary gate is passed after cutover, and the guard removal that waits on those tests.
- **Options.**
  - **A: producer first.** 7b-i's slices 2-3 stay stopped until C70's design, the Manual amendment and the 7b-0 build
    and qualification are done. G2 then exits with D1/D2 gates passable.
  - **B: continue 7b-i now.** The 7b-i owner confirms that R11 covers the cutover conditions and integration. The
    positive-gate cells are disclosed unexecuted at L10, as item 142 did for L9d's T9. C70's source and 7b-0
    proceed in parallel. If they land before G2's exit, those cells are run then; if not, G3 cannot be met on them.
  - **C: keep the stop.**
- **Recommendation: B with C70 commissioned in parallel.** It loses nothing A gains, provided the producer is built
  before the G3 package, and it does not idle 7b-i behind a Manual amendment. Codex recommends A.
- **Meanwhile.** Slices 2-3 and 7a's guards stay as they are.

**C73 (Q8's smaller decision): May the fixture-only gate REJECT salvage defect be repaired now, changing a
regression you pinned?**
- **The question.** Today a REJECT is kept even when it comes from an authenticated human who is not the gate's
  holder, has no retained evidence core, or names a gate that does not exist. Such a REJECT turns the gate REFUSED.
  The Manual already says salvaged records must pass their own checks. Your permission is needed because the change
  narrows what is salvaged (R25) and flips the regression pinned at plan revision 141 on the systems where it
  applies.
- **Options.**
  - **A: repair now.** Refuse invalid REJECTs and keep a valid holder's REJECT, with a valid-REJECT control. This is
    independent of C70 and C72.
  - **B: defer.** The defect stays disclosed at L10.
- **Recommendation: A**, on the scope chosen in C74.
- **Meanwhile.** It is unreachable on the real shadow ledger (F1). The operator check in Q2/Q8 is still owed.

**C74: On which system does the producer and the repair take effect?**
- **Options.**
  - **A (recommended):** on the fixture-only `ssds-rules/4`, by confirming that 7b-0 is part of Phase G step 7b.
    SD-229 already puts step 7b there. Earlier systems keep their current behaviour, disclosed. Existing-ledger
    upgrades stay with `RULESET_ADOPTION`. F1 is unchanged.
  - **A′ (not recommended):** a further new system `/5`. 7b-i's cutover lives on `/4`, so its post-cutover gate cells
    could not run there. The 7b-i detailing says "No `/5`".
  - **B:** change the existing supported systems for new requests, with an explicit compatibility contract and
    old-prefix replay controls. This departs from SD-229 and flips the pinned L8e test.
  - **C:** decide later. All present stops remain.
- **Meanwhile.** Nothing activates. Run the Q2/Q8 operator inventory before any real-ledger derivation change.

## Executed evidence

- `cat /proc/loadavg` was run first (`2.98 3.41 4.47`, then `2.82 3.11 4.05`). Only one process ran at a time.
- A static check, logged in `review/static-check.log`:
  - the prefix is byte-identical (247,258 bytes);
  - the new blob is `23f5212b…`;
  - the diff names one file, `M`, and has parent `81874ed1`;
  - `git diff --check` is clean;
  - the bundle verifies, with SHA-256 `e95c0fab…`;
  - the C-numbers in use run to C74.
- Read-only `git show`/`grep` of the owner texts and code listed above, at `81874ed1` (and of the proposal at
  `741deb0e`).
- **Not run:** the models (none were built or changed), any SSDS, protocol or package suite, and any fixture probe. I
  reused no earlier probe as fresh evidence.

## Not examined

- Which system the L8e `Ledger` fixture's genesis selects (B2's conditional).
- Whether any gate brief is rendered from the real shadow ledger (N1).
- The real ledger.
- `/tmp` records.
- Stage S model files.
- The full 7b-0 proposal beyond §1 and its activation text.
- The plan's revision-209 entry beyond its status line.
- The Codex log.
- PEM: the author's resolution is taken as their record, and PEM stayed cold here.
- Native issue services.

## Required answers

1. **Material findings:** B1-B4 and N1-N5 above. B1 is the conflict with Q8, the stop cost and parallel route, and
   the consequences for exit and G3. B2 is SD-229 and `/4` versus `/5`. B3 is C71 B against SD-228. B4 is C73
   framed as permission for conformance to §8.3 step 6. The misleading renderer line is production-reachable by code
   reading. I have no scientific finding and launched no tools or agents beyond my own shell reads.
2. **Realized results / gate evidence:** none produced or run. I reviewed decision-support text and attributed
   engineering reports only, with no scientific results and no human gate evidence.
   - **Examined:** the owner texts and code listed in the identity table, and the draft against them.
   - **Materially unexamined:** as under "Not examined".
   - **Materiality basis:** could a finding change the stakeholder's choice, the admissibility of a gate or cutover,
     the interpretation of history or F1 exposure?
3. **Variants:** none. I evaluated one candidate, with no analysis, model or parameter variants and no repairs. The
   static check ran once, plus one follow-up grep to resolve a spurious `C76` match (a hash fragment).
   - **Lineage:** this session only. The author's and earlier reviewers' trials are not recounted, and their full
     history is unknown, so I make no project-wide count.
4. **Tensions** (not asked): I relied on no accepted D1/D2 authority for a consequential judgment.
