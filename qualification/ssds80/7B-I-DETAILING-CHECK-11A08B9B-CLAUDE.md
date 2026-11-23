# Claude cross-family check of the 7b-i detailing draft at `11a08b9b`

Governing SSDP **7.2.1** (named by the brief). The reviewer is a Claude-family model (Opus), working as the
independent cross-family reviewer the handoff asks for. The candidate is GPT-family Codex Astra's
`workplans/active/SSDS-8.0-G2-7B-I-DETAILING-DRAFT.md` (blob `7d3b6ca2`) on `codex/7b-i-detailing` at `11a08b9b`,
one commit above `de7ed2e0`. I rebuilt the authority from the owners and did not rely on the drafter's rationale. The
code was read at `de7ed2e0` (a `git archive` export). No tracked file, branch or worktree was changed. No push, no
network, no real ledger.

**Verdict: NO-PASS.** There are two blockers, B1 and B2. Both can be repaired in the draft. Neither needs a
SERIOUS CHALLENGE, though B2's repair may take the form of a stakeholder question.

## SERIOUS CHALLENGE

None. The two inherited limits, SC-L9T1-1 and SC-G2, are preserved correctly with their earliest owners. Nothing I
found makes accepted D3 or Manual text contradictory or unrealizable for 7b-i. B2 is a D4 reading that departs from
a decided meaning. It is not a defect in that meaning.

## Blockers

### B1: conditions 5 and 6 at integration rest on a currency of the cutover record that no owner defines (R2 table rows 5-6, R7 ¶2, T15)

**Draft.** R7: "At `n`, verify that this admitted decision acts and is current in `F`, with its ordinary
basis/standing and continuity controls". The R2 table, condition 5: `ENACTMENT_CUTOVER` "if the admitted attestation
cannot support this integration". T15: "own non-current decision/basis" leads to "own failed permission waits". R7
also invokes "applicable trust-compromise rules" when the signature is reconstructed.

**Owner text it contradicts or exceeds.**
- G2 register, revision-10 S-26 row (SD-230): the signed record "is current only in its own enactment: once per
  enactment, never after the carrier integrates". In this row, "current" means acting in its own enactment. It is not
  a lattice value.
- S-26's settled model, `cutover_gl.cutover_integration`: "Condition 6 is the record acting in this enactment's
  frames (settled)". My probe gives `ENACT` for the record's own enactment and `PENDING` for another.
- Manual §5.5: currency is a value over base and basis entries, computed for evaluated records. Catalogue §8.3 step 3
  says lifecycle records are never superseded.
- Code at `de7ed2e0`: `Support.current(rid)` returns `F` for any kind outside `EVALUATED` (`support.py:31-33`,
  `:205-206`). No lifecycle kind is in `EVALUATED`, and `MODE_TRANSITION` is lifecycle tier (probe). So there are no
  "ordinary basis/standing and continuity controls" for this record. Neither 7a-R2, 7a-R3 nor 7a-R4 gives the record
  a basis or standing either.

**Scenario.** A valid signed `/4` fixture meets conditions 1-4, and its own-enactment record is admitted at `p_c < n`.
A builder who follows R7 literally evaluates `Support(F).current(c)`. The result is `F` for every `MODE_TRANSITION`.
Every cutover then waits `ENACTMENT_CUTOVER`, and T16's positive integration can never pass. The alternative is a
builder who invents the controls, for example by adding `MODE_TRANSITION` to `EVALUATED` or giving lifecycle records
standing. That would be a new currency mechanism in shared `Support` code, which real shadows reach (outside R12's
disclosure), with no owner. Either way T15's "own non-current decision/basis" row has no expected value owned by
anyone.

**Repair.** State the integration premise for conditions 5 and 6 at its owners:
- the one admitted cutover record of `s` in a frame of `e` (7a's query);
- admitted at or before `n`;
- acting in `F` under §5.2/§7.5's frame-acting rule;
- with `F` existing, so the source equality holds (7a-R4);
- with its admission-time signature and designation as 7a verified them.

If a loss boundary (`cont`, §23.6) or a later key compromise should defeat the record, cite the owner text for that,
or route it as a question. Otherwise drop "basis/standing/continuity" and "trust-compromise". T15's non-current row
must then be removed or given an owned expected value. The "attestation cannot support this integration" wording in
condition 5 needs the same treatment.

### B2: condition 2's exemption is narrowed to a whole unchanged tree, which is the alternative the stakeholder did not choose (R4 ¶1, T7, "Material detailing findings")

**Draft.** R4: "An unchanged subject inside an otherwise changed tree does **not** receive the whole-tree exemption
merely because its revision is equal". T7: "Changed other path: no blanket exemption (direct self-equivalence if
endpoints equal)". The header and R4 call the S-27 model's revision-map test a "model limit" that "cannot close the
changed-unrelated-path negative control". The draft also says no C-7b-i question is needed, because SD-232 settles
condition 2's alternatives.

**Owner text it contradicts.**
- The S-27 question the stakeholder answered (gate-lift Stage S round, batch 10, S-27 (d)) is headed "**An unchanged
  revision**". Its proposal: "it holds with none, since no revision changed". Its rejected alternative is
  `needs_equivalence_on_unchanged`: "an equivalence relating the unchanged revisions is still required". The answer
  was "All as recommended" (record item 141, C57).
- The register's S-27 row (b) runs the equivalence "from its pre-cutover revision `rev(s, B)` to its native revision".
  W3 calls (d) "the unchanged-revision exemption".
- The model's settled case `an_unchanged_revision_holds_condition_2`: with `s` unchanged, condition 2 holds with no
  equivalence. The unselected alternative is the separate diagnostic case
  `the_unchanged_alternative_keeps_class_veto_and_endpoints`, which "supports nothing here". The probe gives `True`
  for the settled reading and `False` for the alternative. Codex's own probe reran the settled case and it matched.
- SD-232 (d)'s wording, "a carrier with an unchanged tree", paraphrases the decided item and is narrower than it. A
  whole unchanged tree is one case of an unchanged revision, so the two texts agree on that case. They differ only on
  the case the draft decides.

So the model is not limited here: it computes the decided reading. The draft takes the rejected alternative for the
unchanged-subject, changed-tree case, and it does so as a D4 reading. Under AGENTS.md, two applicable meanings must be
reconciled by their owner, not by a reviewer's or drafter's choice of the narrower text.

**Scenario.** A `MIGRATE` carrier `X` names a D4 subject `s`. It changes only a path outside `s`'s scope that its
contract allows, and `rev(s)` is unchanged. Conditions 1 and 3-6 hold. Under the decided reading condition 2 holds
and `X` integrates. Under the draft it waits `ENACTMENT_CUTOVER` until someone records a `MIGRATION` `EQUIVALENCE`
`(s, r, r)`. That is exactly the self-equivalence the stakeholder did not require.

**Repair.** Pick one:
- Read (d) on the subject's revision, `rev(s, B_Y) == rev(s, M_n(Y))`, with the whole unchanged tree as a sufficient
  case. Change R4, T7 and the header finding to match. Keep "a meaning change in the carrier fails closed" (SD-232
  (c)) as it is.
- Or, if the drafter holds that SD-232's "tree" binds, raise **C-7b-i-1** with both options and recommend the
  revision reading, since it is what was asked and answered. Keep the cutover failing closed until it is answered.

Either way, remove "No new C-7b-i question is required … condition-2 alternatives" or qualify it.

## Notes

- **N1 (R4, T7): the empty branch is not the same as an unchanged tree.** `icommit_spec`'s empty branch is
  `merged == head_tree` (`derivation/icommit.py:151-152`). That holds for an unchanged `X`, but also for a changed `X`
  whose change is already at the head. In that case `Y = X`, `tree(C_Y) != tree(B_Y)`, and R4's endpoints
  `rev(s, B_X) -> rev(s, M_n(Y))` are not the held pre-cutover revision `rev(s, H)`. S-16 (S-27 "The revisions") may
  route such an `X` to a new iteration. Say so, and add the control to T7, instead of writing "on the empty branch …
  check its unchanged tree".
- **N2 (slices): T23 belongs to slice 2.** T23 covers replay `Undecidable`, which replaces 7a-R8's readback guard.
  T22 covers cold and checkpoint parity for the new fold. Both are owned by slice 3, but slice 2 removes both guards
  and lands the fold. 7a's rule is "one owning slice at the first complete real-owner boundary", and R8's rule is "no
  partial commit may allow an unchecked subject cutover". Under those, T23, and T22's at-integration checkpoint, belong
  to slice 2. "Full T2-T21" in slice 2 also overlaps slice 3's "D1/D2 consumer half of T16/T21", and the line between
  them should be stated.
- **N3 (R3, R12): parsing the new policy key on old systems is a choice.** The register left to 7b-i whether old
  systems parse the key, so this is 7b-i's choice. But "SD-228 permits … Thus parsing … is a shared-code effect on old
  systems too" is not entailed. The alternative is system-gated parsing, like 7a-R2's form gating, which keeps
  `/1`-`/3` byte-identical. Record the choice with its reason, and put an old-system historic-policy replay control in
  T24. The baseline parser refuses the key (`unknown policy key in domain D4`), so this choice changes what real
  shadows accept.
- **N4 (R2, missing negatives): the same-request controls.** R2 says nothing co-submitted can supply a missing
  premise. Add explicit controls for an `EQUIVALENCE`, a `RECONSTRUCTION_PROPOSAL`, a `LEGACY_RELEASE` or a
  prospective `ACCEPTANCE` carried in the integrating request itself, for conditions 1-4. Today T3 and T18 cover only
  part of this.
- **N5 (R8): the token for condition 3.** §7.6's enactment condition groups a cutover's prospective acceptance with a
  promotion's, and that grouping is `ENACTMENT_MISSING`'s family. Mapping a missing cutover acceptance to
  `ENACTMENT_CUTOVER` only is a defensible D4 choice, since both tokens are non-merit and condition 3 is one of
  conditions 1-6. Name it in L10's token-placement disclosure as a choice, not as derived from the owners.
- **N6 (R8, L10): permanent waits.** A non-merit wait can be permanent: a standing `NOT_EQUIVALENT` veto, or a
  once-per-enactment record that can never act again. Such an `X` stays pending with no Admission route to a new
  iteration. The draft says it does not guarantee liveness, and B9-G11 decides the class. Add the permanent case to
  L10's list.
- **N7 (R6): R6 is sound.** It matches B9-G22's reading ("an earlier admitted promotion") and
  `eligible_releases(support, subject, source, frame, carried=True)`'s documented use
  (`legacy_release.py:211-231`). I did not check `_carried` on a cutover frame (a mode-only delta). The slice-1 tests
  should include one.

## What I checked and found consistent

- **Conditions 1 and 3.** Condition 1 reads `H`'s pre-cutover triple and the held policy, with §19.3's minimum. The
  defaults are not floors (register policy row). Condition 3 consumes 7a's cutover-specific preflight, and
  `binds_tenure` is reconstructed at `D_{k-1}[Y]`, as `support.py:375-416` does today.
- **Condition 2's other readings.** These are literal and match the decision: (a) `MIGRATION` only, (b) one
  equivalence on the subject in its recorded direction, (c) a separately governed change is other work, failing
  closed. "Current" means `T` (Manual §5.5's lattice labels `T` "current" and `P` "provisional"), which the draft
  discloses.
- **Condition 4.** Prior admitted promotion plus L8i's owner. There is no carve-out release premise for an original
  whole subject or an ex-`UNGOVERNED` one.
- **`ENACTMENT_CUTOVER`.** It goes in integration `REASONS` at step 4 and stays out of `MERIT_*`. Lifecycle windows
  keep 7a's `ENACTMENT_FRAME`. Catalogue §19.5's `ENACTMENT_*` family is satisfied, and R198's pattern (a token at the
  boundary its detailing names, with a negative test) is followed. B9-G11's non-merit reading and 61cd09b N6 (b) are
  respected.
- **Trial suppression.** It extends the existing `ENACTMENT_MISSING`/`inherits_modes` exclusion
  (`engine.py:1383-1385`) and keeps the never-lost salvage. On the principal one-request path, `integration_codes`
  reasons reject before any trial (`engine.py:1505-1507`), and 7a's separate-record rule keeps a cutover off that
  path.
- **The fold.** It acts at the accepted `ADMISSION` whose `integrates` resolves to `e`, empty or equal-commit
  included. That is already registered by `integrates` (`history.py:180-186`). Replay is validated on prefix `k-1`,
  as the `/3` fold already does with `Support(State(self, position - 1))` (`history.py:144-160`). `DERIVATION_VERSION`
  is `ssds-derivation/4` at baseline, distinct from `ssds-rules/4`.
- **The guard.** 7a-R8's guard is replaced only together with the fold, replay and trial exclusion. 7a's T4-T6 codes
  are kept, T12 and T15 are replaced, and 7a-era `/4` receipts are preserved and rebuilt.
- **Boundary.** B9-G13 and later go to 7b-ii..iv, and unit-native, rollback, re-cutover and fence trajectories are
  not absorbed. R9's "fold does not undo on a later fence" is a 7b-i invariant, not a 7b-iv qualification. The
  dependencies on 7a slices 1-4 and revision-11 rows 1, 2(a) and 3 are named.
- **F1.** Construction argument consistent with 7a-R9. The shared reachable code (policy parse, cache version, proof
  and reason classification) is disclosed, subject to N3.

## Executed evidence

All probes were serial. The 1-minute load was 7.63 and then 7.45.
- `review/probe-review.py` and `review/probe-review.log` used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`
  over a `git archive de7ed2e0` export at `/tmp/claude-1000/src`. Results:
  - `MODE_TRANSITION` is not in `EVALUATED`, and no lifecycle kind is (B1).
  - S-27 settled `condition_2` with an unchanged subject revision and no equivalence gives `True`; the unselected
    alternative gives `False` (B2).
  - S-26 `cutover_integration` gives own enactment `ENACT`, other `PENDING` (B1).
  - The `icommit_spec` empty-branch test is `merged == head_tree` (N1).
- `review/run-models-seeds.log` ran `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` from the
  repository's `qualification/ssds80/models`. That directory and `judgment_disagreement_model_check.py` are
  byte-identical to `de7ed2e0` (`git diff --quiet`). Exit 0, `seeds: OK`. `cases_gl_cutover`: 48 cases, 0 misses.
- The rest is reading: the owners named in the brief, and the code paths `integration_codes`, `integration_frame`,
  `integration_target`, `icommit_spec`, `History._fold`, `Support.binds_tenure`, `prospective_witnesses`,
  `reconstruction_status`, `eligible_releases` and `checks.py` `REASONS`/`MERIT_*`. I reused Codex's probe logs as
  data only.

## What I did not examine

- The 7a build (`codex/7a-build`) and the revision-11 build (`codex/g2r11-build`).
- Any production run of the proposed behavior.
- Admission step 9 and the publisher.
- The `checkpoint` and restore code in detail.
- `legacy_release._carried` on a cutover frame.
- Catalogue §13.3.
- `cases_s5_14_25.py` and `cases_s5_7.py` case by case; they were covered only by the full seed run.
- The 7a review records beyond the RN list.
- Codex's full run log.
- The S-16 text itself (N1 is conditional on it).
- Whether any real shadow policy carries the new key (N3).

## Required answers

- **Material findings.** B1 and B2 (blocking) and N1-N7, above. I launched no agents. I ran two read-only probes and
  report their findings above.
- **Realized results or gate evidence.** No realized scientific results and no G2/G3/G4 gate evidence were produced,
  run or reviewed. Null envelope:
  - examined: the draft, its bound owners, the baseline code paths listed, the design-model seeds, and Codex's probe
    logs as data;
  - not examined: any built 7a, revision-11 or 7b-i behavior, any real ledger, publisher trajectories, full
    regression, and the items under "What I did not examine".
- **Variants.** One review of one candidate. Two probe scripts were each run once, with no edits after seeing results:
  one model seed run and one read-only probe. No parameter variants, no selection, no held-out data, and no delegated
  or resumed work.
