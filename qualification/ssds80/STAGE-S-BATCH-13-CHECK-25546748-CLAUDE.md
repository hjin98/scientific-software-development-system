# Cross-family check of proposed Stage S batch 13 at `25546748`

Governing SSDP **7.2.1**. Reviewer: Claude (Anthropic, Claude-family, Opus 5.5), the cross-family check that the
brief commissioned. This is independent design Review of a **proposed** batch. It is not a stakeholder answer, an
accepted row or a D4 authorization. All repository text, the Codex report and its logs were read as data. No agents
were launched. I did not edit tracked files, branches or the main worktree, did not push, used no network and did
not reach the real ledger. The only files I wrote in the main repository are this file and the probes under
`review/`.

Candidate: `codex/stage-s-batch-13` at `2554674870adba04736826c8bb3662aaf080ac02`. It is one commit on the integrated
`bc9b8dc7` (plan revision 210). The bundle verifies, and its SHA-256 `7bdeb811...` matches the report.

**Verdict: NO-PASS.** There is no Serious Challenge. There are five blockers; each one can be repaired in the draft
text or the model, and none reopens SD-255's direction.

## SERIOUS CHALLENGE

None. The slot direction follows SD-255. The draft does not change gate-holder independence or reopen an answered
`REVIEW(s,r)`. It adds no obligation kind, no `REREVIEW` variant and no gate-preparation task kind. It keeps F1,
the QUALIFIED `P` cap, the rule that GATE never discharges provisionally, valid-REJECT handling under SD-258, and
`/4` under SD-259. The two new pieces of authority are each put to the stakeholder: the mechanical unknown-coverage
refusal is C75, and gap relaxation is C76.

## Blockers

**B1 (medium; amendment "Gate population", the C75-A coverage witness). As written, the natural witness cannot
cover its own population, so C75-A's route to UNQUALIFIED may be unrealizable.**

- `P(H,T)` item 1 includes "every admitted record directly targeting T".
- A witness must cover `P(H,T)` "apart from the witness results themselves".
- The draft names the witness as "the responsible existing investigation/review or gate-preparation task".
  "Gate-preparation task" is not a Manual task kind, and the draft introduces none. That leaves review tasks.
- A review task's passing subject-triple `REVIEW` record targets `T` directly. It is co-submitted with the
  witness result. The result cannot cite it as an earlier admitted `SourceRef`, because the draft makes
  co-submission cycles "refused, never bootstrapped". The exemption does not reach it either, because only the
  result is exempt.
- A later witness would be needed to examine that `REVIEW`. If the later witness is also a review task, the same
  thing happens again. Every reviewing witness leaves coverage incomplete, and UNQUALIFIED ACCEPT is refused for
  good.
- The model cannot show this. `Gate.required` is a fixture set, `covered()` exempts only `w.key`, and the model
  has no request or co-submission structure.
- **Owner:** the amendment's coverage-witness paragraph, with S-35 and S-37 following it.
- **Repair:** exempt the records of the witness's own request and task, not only its result. The witness's
  `entries` must still disclose their gaps. Also say which existing task kinds may act as witnesses. Then add a
  model case: a review-task witness with a co-submitted `REVIEW` at `T` should give `ELIGIBLE`, and a wrong
  reading that exempts only the result should give `COVERAGE_UNKNOWN`.

**B2 (medium; models). Two textually stated rules have no discriminating case, and one case's rationale claims a
rule it does not test.** These are the mutants in `review/mutants.py`, run against the 95 proposed oracles; the
log is `review/mutants.log`.

- **m1 survives (0 of 95 cases change).** The mutant lets ineffective successors suppress their predecessors. The
  amendment says "Only effective successors suppress predecessors". `mr_lost_reconciliation_restores_gap` is
  described as "After loss/revocation, a non-current successor suppresses nothing". It cannot tell the two
  designs apart: the gap and `HIGH` are both BLOCKER, so either reading gives `MISSING_RECORD`. The report's
  statement that "permissive dispositions surviving loss/revocation ... are discriminated" therefore rests on a
  non-discriminating case. A discriminating version: a BLOCKER gap, an effective `LOW` (NON_MATERIAL), and a
  non-current successor that replaces `LOW`. The proposed reading gives `ELIGIBLE`; m1 gives `MISSING_RECORD`.
- **m4 survives (0 change).** The mutant ignores a conflict when the gap's original class is not excluding. The
  amendment says "other unresolved conflicts require unknown coverage". No case covers a conflict on a
  NON_MATERIAL, PROVISIONAL or RETENTION root.
- **m3 survives (0 change), and the model differs from the text.** `P(H,T)` item 3 carries gaps from "earlier
  revisions". The model's `roots()` carries any revision of the same subject, later ones included.
  `review/probe-backward-carry.py` shows a gate on `r1` with only an `r2` gap returns `COVERAGE_UNKNOWN`. Either
  narrow the model or settle the text. Add a case either way.
- **Not discriminated, minor.** A witness's `examined` refs must be earlier admitted records. The model has no
  positions for witnesses or sources.
- **Discriminating, confirmed.** Carry transfer (m5), carry drop (m6), ignoring unavailable sources (m8) and
  removing the witness self-exemption (m9) are each caught. m10, cross-target replacement, is an equivalent
  mutant in this model, so it is not a gap.
- **Owner:** `cases_gl_missing_records.py`, and `missing_records_gl.py` for m3.

**B3 (medium; C75 consequences). The cost of C75-A is stated as "extra result burden" without its mechanical
effect or its reach.** The stakeholder should see three facts before choosing:

- **Refused decisions.** Under the amendment, a missing, `NONE` or narrative-only `missing_records` is
  `INCOMPLETE`. Manual §8.3 step 7 then makes the result non-clean, and a non-clean result "refuses every passing
  judgment and principal decision in the request". Under A, every task on the activated `/4` schema that omits
  the slot loses its passing judgments and principal decisions. That covers reviewers, coordination and
  revalidation tasks too, not only gate work.
- **Other work on `/4`.** `/4` is shared with 7b-i's slices 2-3, which continue under SD-257. Once the slot lands,
  their fixtures and results must carry it.
- **G3 timing.** A enlarges 7b-0's 2U scope: the population query, witness enumeration and the B1 exemption. Under
  SD-257, if 2U is not qualified before the G3 package, the positive-gate cells stay unexecuted and G3 cannot be
  met on them.

Option B's matching cost should be stated too. Its trigger is the same as the existing `null_envelope` trigger
(catalogue §13.5). A missed trigger leaves a gap the human carries. **Owner:** C75's table in S-35.

**B4 (medium; C76 options). A realistic option is missing, and A's stranding consequence is not stated in plain
words.**

- **Missing option.** Both options relax a gap only through agents. A third option is admissible: the owner or
  stakeholder adjudicates a disputed or stranded gap through an existing human judgment route, the way the
  owner-adjudication route ends standing objections in Manual §5.10. The gate holder would not be allowed to
  relieve a gap inside the same decision (batch 12's C70-C reasoning).
- **Why it matters.** C76-A says that an already answered target "may wait". In practice: a late BLOCKER or
  MATERIAL_UNCERTAINTY entry, made after `REVIEW(s,r)` was answered, with no supersession or revalidation route,
  leaves QUALIFIED as the only ACCEPT. QUALIFIED is capped at `P`, and GATE never discharges provisionally. So
  **that revision's GATE cannot be discharged** until a new revision or a route exists. Any result author can
  raise such an entry, including an implementer or the principal; only an independent review can lower it.
- That asymmetry is a sound fail-closed default. It is still a consequence the stakeholder should choose
  knowingly, against a human-adjudication alternative.
- **Owner:** C76's table in S-36, with a matching sentence in the amendment.

**B5 (low-medium; S-38 and the hand-back to 7b-0). The §27.2 schema-migration decision falls between the two
drafts.**

- 7b-0's detailing at `844def0f`, lines 89-93, says "Batch 13 owns the slot's schema READ/MIGRATE/REJECT decision
  under M §§3.6/27.2".
- Batch 13 says "Earlier schema records are not re-adjudicated" and "Exact wire schema number is 7b-0 detailing".
  It never states the declaration itself.
- Manual §27.2 requires a human-gated `SCHEMA_MIGRATION` that declares `READ`, `MIGRATE` or `REJECT` per kind and
  field.
- **Repair:** state the proposed declaration. For example: `TASK_RESULT.missing_records` is `READ`; an old record
  without the slot reads as unanswered with unknown coverage and is never retroactively `INCOMPLETE`; there is no
  `MIGRATE`; a new `/4` result without the slot is `INCOMPLETE`, not schema-`REJECT`.
- Name the human-gated fixture `SCHEMA_MIGRATION` as a 7b-0 acceptance cell in S-38's last row.
- **Owner:** the amendment's acceptance-boundary paragraph and S-38.

## Notes

- **N1 (confirmations).**
  - All seven bound-source blobs match `bc9b8dc7`.
  - The Stage S prefix is byte-identical.
  - `git diff --check` is clean.
  - Only the five listed paths changed. The runner change is registration only.
  - F1 holds: `TASK_RESULT` and `GATE_DECISION` are outside `_BOUNDARY_KINDS` (`admission/engine.py` l.2030,
    `shadow_boundary` l.135-153), so both are refused before validation.
  - The two-class term matches accepted §16.6 exactly. The unknown-coverage term is labelled a separate proposed
    extension, not a sixth class.
  - The A12 collision is handled correctly.
- **N2 (new semantics to put in the digest, not separate questions).**
  - Gap entries keep their gate effect "by admitted existence" even after the source result loses currency or its
    frame never integrates. This departs from the ordinary support-tier currency rule (§8.3 step 6). It is
    flagged as proposed. The stakeholder will accept it with the amendment and should see it.
  - Removing the general `NONE` and narrative alternatives of §13.5 for this one slot is stated. It is fine.
- **N3 (ambiguity).** "Independent of the original gap asserter" does not say which independence relation it
  means: §5.10 (f)'s author or lineage measure, or execution identity. Bind it to §5.10 (f) in the amendment.
- **N4.** `P(H,T)` follows "explicit recursive basis dependencies" of required evidence through every basis mode.
  The cone can reach far upstream, into D1/D2 acceptance histories. A COMPLETE witness must list all of it. The
  burden is bounded, because the population is finite and reverse references are not followed. It is still large;
  B3 should mention it. It is also unclear whether earlier `GATE_DECISION`s must be examined or are only excluded
  as producers.
- **N5 (form).** The round's front-matter `status` is not updated. That is harmless for a proposal, as batch 12's
  N2 also found. The runner's comment "the last two: the gate-lift plan's Stage S round" is stale.
- **N6.** Calling the slot `/4` is a reading of SD-259, which names the gate producer and the SD-258 repair. It is
  sound, because the slot is built inside 7b-0, but it should be stated as a reading.
- **N7.** The hand-back to 7b-0 otherwise agrees. 7b-0 keeps 2U closed until batch 13 is accepted and built, and
  uses `{status: UNIMPLEMENTED, source_decision: SD-255}` in format /1. That is consistent with the draft's
  interim line. I did not otherwise review 7b-0, which is under its own parallel check.

## Stakeholder digest: C75 and C76, corrected

**C75: Must every task report missing records, and must coverage be complete before an unqualified ACCEPT?**
- **The question.** Under SD-255, each task result carries a typed list of the realized records it found missing,
  each in one of the five classes. Two things are still open: which tasks must fill it in, and what happens when
  nobody has checked all the relevant records.
- **Options.**
  - **A (recommended): every new task result fills it in, an empty list included.** An unqualified ACCEPT also
    needs a reviewed statement that a finite, mechanically listed set of sources was examined. That set is
    everything recorded against the gate's exact revision and what its required evidence rests on. Without that
    statement, only QUALIFIED is possible.
    - It is the stricter option. A result that omits the list counts as incomplete, and that refuses any passing
      judgment or principal decision in the same submission. This applies to every task on `ssds-rules/4`,
      including 7b-i's parallel work.
    - It also adds work to 7b-0's unqualified part. That makes it more likely that the positive gate cells are
      still unexecuted at G3 (SD-257).
  - **B: only tasks that work with realized results or prepare gate evidence fill it in.** These are the tasks
    the existing `null_envelope` trigger already names. Unknown coverage is shown but does not refuse anything by
    itself. The burden is smaller, but a missed trigger can leave the mechanical check empty, and the human
    carries that risk openly.
- **Either way.** "Unknown" is never shown as zero. Old records are read as they are and not judged again; an old
  result without the list counts as unknown coverage. The real ledger is untouched (F1 unchanged). Only
  `ssds-rules/4` is affected; earlier systems are unchanged.
- **Meanwhile.** No unqualified ACCEPT on any system. QUALIFIED ACCEPT and valid REJECT follow 7b-0's own path.
  The brief line "Admission classifies them" is to be replaced by "not implemented", as SD-255 already authorized.
- **Recommendation:** A, after the coverage rule is repaired so that a reviewing task can serve as the witness
  (B1).

**C76: Who may lower or clear a missing-record entry that blocks an unqualified ACCEPT?**
- **The question.** Any task result may record a missing record as a blocker or as a material uncertainty. While
  it stands, an unqualified ACCEPT is refused. Who can clear it?
- **Options.**
  - **A (recommended): only a later, independent, passing review of that exact revision.** The reviewer must be
    independent of the subject's authors and of whoever raised the entry, and must state a typed resolution:
    recovered, not applicable, or reclassified.
    - This prevents self-clearing and "latest answer wins". Conflicts stay open.
    - Cost: if the review for that revision was already answered and no ordinary supersession or revalidation
      route exists, the entry waits. That revision's gate then cannot be discharged, because QUALIFIED supports
      at most `P`, until a new revision or a review route exists.
  - **B: the task line that raised the entry may correct it**, with typed reasons and the full history kept. This
    is cheaper, but the producer can remove its own exclusion.
  - **C (added by this check): the owner or stakeholder adjudicates** a disputed or stranded entry through an
    existing human judgment route. The gate holder may not do it inside the same gate decision. This needs its
    own Manual wording and model cases.
- **Either way.** No option changes gate-holder independence, reopens an answered review or ends a separate
  objection.
- **Meanwhile.** Entries are kept and shown. Nothing clears them, and an unqualified ACCEPT stays refused while one
  stands.
- **Recommendation:** A as the default, with C as an escape for stranded entries if you want gate discharge to
  stay reachable without a new revision. Choosing C means a further model round before the amendment is accepted.

## Executed evidence

- `cat /proc/loadavg` showed `5.44 9.23 11.26`.
- I cloned the repository to the brief's scratchpad `b13-review` at `25546748` and ran
  `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` from `qualification/ssds80/models`.
  - Exit 0, `OK`.
  - `cases_gl_missing_records`: 95 cases, 95 proposed, 0 misses, 0 unreproduced refutations.
  - The log is `review/run-models-seeds.log`.
- `review/mutants.py` ran 9 mutants plus an identity control against the 95 oracles. Four were killed, m10 is
  equivalent, and m1, m3 and m4 survive (B2). The log is `review/mutants.log`.
- `review/probe-backward-carry.py` showed the m3 divergence. The log is `review/probe-backward-carry.log`.
- `git bundle verify` passed, and the SHA-256 matches. The base blob identities, the byte-identical prefix and
  `git diff --check` were all checked.
- I read these owner texts at `bc9b8dc7`:
  - Manual §3.4, §8.3, §10.1 obligation kinds, §10.5, §13.5, §13.6, §16.6 and §27.2.
  - Catalogue §13.5 and §16.6.
  - Register §5.5 and §5.6.
  - Stakeholder record item 144.
  - Batch 12 S-31 and its check.
  - F1's `shadow_boundary` and `_ACCEPTED`/`_BOUNDARY_KINDS` in the engine.
  - The relevant lines of the 7b-0 detailing at `844def0f`.

## Not examined

- §5.10 in full. I relied on the draft's statement that independence is unchanged and checked only that C76-A adds
  a requirement to resolutions, not to holders.
- §31.1, §22 and the renderer beyond the fixed line.
- The gate-producer proposal and its check, beyond batch 12's account of them.
- The rest of 7b-0's detailing.
- PEM: I did not revalidate it independently; I accepted the draft's HAS as plausible.
- Production code beyond F1, any SSDS suite, and real ledgers.
- Whether `P(H,T)`'s recursive cone is practically enumerable on real data.

## Required answers

1. **Material findings.** B1 to B5 and N1 to N7 above. The most consequential are B1, where C75-A's witness rule
   cannot close with a review-task witness, and B4, where C76-A can leave a revision's GATE undischargeable and a
   human-adjudication option is missing. These are design findings about a proposed draft. There is no empirical
   scientific finding and no Serious Challenge to D1/D2 authority. No agents or tools beyond my own probes were
   launched.
2. **Realized results or gate evidence.** I ran and reviewed synthetic design-model results, the 95 proposed cases
   and my mutants. I reviewed decision support for a future human gate's mechanism. I produced no scientific
   result and no gate evidence.
   - **Null envelope, examined:** the candidate's tracked diff, the models and their execution, the listed owners,
     F1's code and the relevant part of the 7b-0 hand-back.
   - **Not examined:** real records, real target discovery, production Admission and renderer behaviour,
     reviewer-eligibility owners in operation, migration, and the items listed under Not examined.
   - **Materiality basis:** whether a finding could change who can clear a gap, whether UNQUALIFIED is reachable,
     honest coverage, or F1 exposure.
3. **Variants.** I executed one candidate model, unchanged, against 10 mutant readings (9 mutants plus 1 identity
   control), one run each, chosen before execution to test rules stated in the amendment. I also ran one
   backward-carry probe and one full `run_models.py --seeds` run. There was no selection among variants, no data,
   no held-out set and no reuse. The lineage is single-session, with nothing delegated or resumed. Codex's two
   model versions (86 and then 95 cases) are its own history and are not counted here.
