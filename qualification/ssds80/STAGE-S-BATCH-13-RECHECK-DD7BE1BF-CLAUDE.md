# Bounded recheck of proposed Stage S batch 13 Repair 1 at `dd7be1bf`

Governing SSDP **7.2.1**. This is the bounded recheck the coordinator requested from the same Claude-family
reviewer (Claude, Opus 5.5) who checked `25546748` (`check-25546748.md`). The rules are unchanged:

- Repository text, the Codex repair report and the evidence logs were read as data.
- No agents were launched.
- No tracked edits, no push, no network, no real ledger.
- In the main repository I wrote only this file and logs under `review/`.

Candidate: `codex/stage-s-batch-13` at `dd7be1bf1d7e2efa3cdef2ac536adbfa626b9f43`, whose parent is `25546748`.
`codex-stage-s13-r1.bundle` verifies, and its SHA-256 `91eca4b5...` matches the report.

**Verdict: PASS.** All five blockers, B1 to B5, are closed at their owners. Notes N1 to N7 are addressed. No new
blocker and no Serious Challenge were found. Two new notes concern the stakeholder digest and how the parallel 7b-0
repair is named; both are handled in the digest below and need only a one-line rebinding when the batch is
recorded. SC-GP-R1 stays open until the amendment is accepted and the register disposition is reviewed. This PASS
covers the proposal only. It is not acceptance of the amendment and not build authority.

## Blocker dispositions

- **B1: closed.** The witness exemption now covers the eligible witness's whole authenticated request and task, its
  co-submitted subject-triple `REVIEW` included.
  - The exemption comes from admitted request and task bindings, never from a list the author supplies.
  - It exempts records only from being examined; all their gaps and dispositions are still projected.
  - The witness kinds are named: `INVESTIGATE`, subject-triple `REVIEW`, and `REVALIDATE` under the original
    contract. There is no `GATE_PREPARATION` kind.
  - Records in unrelated requests with the same target are not exempt. `examined` refs must be strictly earlier.
  - Model cases cover each of these points: `review_request_witness`, `exempt_request_gap_visible`,
    `unrelated_request_not_exempt`, `witness_kind_*`, `witness_kind_refused_*` and `examined_not_earlier_*`.
- **B2: closed.** I reran my unchanged `review/mutants.py` against `dd7be1bf`; the log is
  `review/recheck-mutants.log`.
  - m1 is now killed by 3 cases, including the new `ineffective_successor_keeps_low`. The case
    `lost_reconciliation_restores_gap` now discriminates.
  - m3 is killed by 1 case, and m4 by 4 (one conflict on each non-excluding class, plus the restored conflict).
  - m5 (3 cases), m6 (3), m8 (1) and m9 (7) are killed.
  - The identity control m7 and the equivalent mutant m10 do not change any case, as expected.
  - The backward-carry probe (`review/recheck-probe-backward-carry.log`) now gives `ELIGIBLE` for an r1 gate that
    has only an r2 gap. "Earlier" is now an explicit predecessor relation, not lexical order
    (`revision_order_not_lexical`), and a `backward_carry` wrong reading is refuted.
- **B3: closed.** C75's table now states:
  - the refusal across the whole request under §8.3 step 7;
  - that this applies to every task on `/4`, 7b-i included;
  - the larger 7b-0 scope and its G3 exposure under SD-257;
  - B's `null_envelope` trigger and the risk it leaves to the human.
- **B4: closed.**
  - A's cost is stated: a revision whose GATE cannot be discharged.
  - Option C is added. A policy-authorized human owner or stakeholder adjudicates through the existing
    `HUMAN_QUESTION` to `HUMAN_ATTENTION` to `HUMAN_DECISION ANSWER` route, with typed content by `content_ref`.
    Its conditions: §5.10 (f) non-authorship against both the subject and the gap asserter, an answer admitted in a
    separate earlier request, the same target-local, replacement and conflict rules as A, and no effect unless C is
    selected.
  - I checked that these record kinds and the `ANSWER` outcome exist in catalogue §3.4 (l.495). The C cases cover
    the positive path and each failed condition.
- **B5: closed, and consistent with 7b-0 at `da2744d4`.**
  - Batch 13 now declares `TASK_RESULT.missing_records = READ` with no `MIGRATE`.
  - An old result without the slot reads as unanswered with unknown coverage. It is never retroactively
    `INCOMPLETE`.
  - A new `/4` result without the slot is `INCOMPLETE`, not a schema `REJECT`. Malformed typed shapes are still
    refused.
  - S-38 names a human-gated signed fixture `SCHEMA_MIGRATION` acceptance cell, with old-absent, new-absent,
    new-empty and malformed controls.
  - 7b-0's §7b0-R1 at `da2744d4` still says "Batch 13 owns the slot's schema READ/MIGRATE/REJECT decision". It
    READs earlier records under their bound system, authorizes no automatic MIGRATE, and says "Rebind its exact
    accepted version before slice 2". The two sides now fit together without a gap or an overlap.

## Notes

- **N1 to N7 are addressed.**
  - N2: the existence-based persistence, and its departure from §8.3 step 6, is now prominent in S-36 and in C76.
  - N3: independence is bound to §5.10 (f), and an execution-id difference alone is insufficient.
  - N4: earlier `GATE_DECISION`s are in P and must be examined; they are only excluded as producers. The traversal
    is O(V+E) with no silent cap.
  - N5: the front-matter status is updated and the runner comment is fixed.
  - N6: `/4` is stated as a reading of SD-259.
  - N7: preserved.
  - The structural checks pass: only the five paths changed, `git diff --check` is clean, and the pre-batch-13
    prefix is unchanged apart from the requested front-matter line.
- **RN1 (new; rebinding to 7b-0's repair).** Batch 13 still binds 7b-0 at `844def0f` (l.194) and uses its slice
  name "2U". It also says "QUALIFIED and valid REJECT depend on 7b-0's own qualified route". In the repaired 7b-0
  at `da2744d4`, 2Q has merged into slice 2, and **neither QUALIFIED nor UNQUALIFIED ACCEPT is admitted until
  batch 13 is accepted, built and qualified** (l.30-33, l.40). So until then *every* ACCEPT on `/4` is refused,
  not only UNQUALIFIED, and C75-A's added work delays slice 2 as a whole.
  - Nothing in batch 13 contradicts this, but its "meanwhile" wording undersells it.
  - Repair: one line rebinding to `da2744d4` and slice 2, made when the batch is recorded. The corrected digest
    below already states it.
- **RN2 (new; digest).** Under C, the same person who later holds the gate may clear a gap first, in a separate
  earlier ANSWER, if they are independently the policy-authorized owner or stakeholder. They can then sign an
  UNQUALIFIED ACCEPT. The amendment says this ("The same person may act earlier only if independently eligible").
  The stakeholder should see it plainly: choosing C lets an eligible human relax an agent's blocker in two
  recorded steps. The digest says so.
- **RN3 (correction to my own check).** In `check-25546748.md` I described the mutant script as "9 mutants plus an
  identity control". The executable count is **8 mutants plus identity control m7, 9 variants in all**; m2 was
  only a comment. Codex's report is right on this.
- **RN4 (minor; model).** The model's `WITNESS_KINDS` contains `REVIEW` without separating subject-triple reviews
  from other review target types. The text restricts the witness to subject-triple reviews, and the build must
  test that. This is not decision-relevant at Stage S.

## Final stakeholder digest: C75 and C76

**C75: Must every task report missing records, and must coverage be complete before an unqualified ACCEPT?**
- **What is asked.** SD-255 chose a typed list of missing realized records in task results. Two things are still
  open: which tasks must fill it in, and what happens when no one has checked every relevant source.
- **Options.**
  - **A (recommended): every new task result on `ssds-rules/4` fills it in, an empty list included.** An
    unqualified ACCEPT also needs current, complete coverage statements from eligible investigation, review or
    revalidation tasks. Their sources are a finite, mechanically listed set: everything recorded against the exact
    revision, what its required evidence rests on (possibly long D1/D2 histories), earlier gate decisions, and
    earlier revisions' gaps awaiting screening.
    - A reviewing task can serve as its own witness; its own records are exempt from examination, never from
      display.
    - Without that coverage, only QUALIFIED is possible, and QUALIFIED never discharges a gate.
    - **Cost.** A result that omits the list counts as incomplete, which refuses every passing judgment and
      principal decision in the same submission. This applies to every task on `/4`, including 7b-i's parallel
      work. It also adds work to 7b-0's slice 2. If slice 2 is not qualified in time, the positive gate cells stay
      unexecuted and G3 cannot be met on them (SD-257).
  - **B: only tasks that work with realized results or prepare gate evidence fill it in.** These are the tasks
    the existing `null_envelope` trigger already names. Unknown coverage is shown but does not refuse anything by
    itself. The burden is lighter, but a missed trigger can leave the mechanical check empty, and the human
    carries that risk openly.
- **Either way.**
  - "Unknown" is never shown as zero.
  - Old records are read as they are and not judged again; an old result without the list counts as unknown
    coverage, never as incomplete.
  - Nothing is migrated.
  - Earlier systems are unchanged, the real ledger is untouched (F1), and there is no `/5`.
- **Meanwhile.**
  - No ACCEPT of any kind, qualified or unqualified, is admitted on `/4` until this design is accepted, built and
    qualified. Only valid REJECTs can be admitted.
  - The gate brief line "Admission classifies them" is to be replaced by "not implemented; coverage unknown", as
    SD-255 already authorized.
- **Recommendation: A.**

**C76: Who may lower or clear a missing-record entry that blocks an unqualified ACCEPT?**
- **What is asked.** Any task result may record a missing record as a blocker or as a material uncertainty,
  including a result from an implementer or the principal. The entry keeps blocking even after its source result
  goes stale or its line of work is abandoned. That is a deliberate departure from the ordinary currency rule.
  Who can clear it?
- **Options.**
  - **A (recommended default): only a later, independent, passing review of that exact revision.** The reviewer
    must be independent of the subject's authors and of whoever raised the entry, by the Manual's author and lineage
    rule, and must give a typed resolution: recovered, not applicable, or reclassified.
    - This prevents self-clearing and "latest answer wins". Conflicts stay open until they are explicitly
      reconciled.
    - **Cost:** an entry raised after the revision's review was already answered, with no supersession or
      revalidation route, leaves that revision's gate impossible to discharge until there is a new revision or a
      route.
  - **B: the task line that raised the entry may correct it**, keeping typed reasons and the full history. This is
    cheaper, but the producer can remove its own exclusion.
  - **C (optional, added to A): a policy-authorized owner or stakeholder adjudicates** a disputed or stranded entry
    through the existing human-attention question and answer, with typed content.
    - It must come in a separate, earlier decision, never inside the gate decision itself.
    - It requires non-authorship of both the subject and the entry.
    - It can rescue an answered-review strand, at the cost of human work and extra qualification.
    - The same person who later holds the gate may do this first, if they are independently an eligible
      owner or stakeholder.
- **Either way.** No option changes gate-holder independence, reopens an answered review, ends a separate
  objection or repairs missing required evidence.
- **Meanwhile.** Entries are kept and shown, and nothing clears them.
- **Recommendation:** A. Add C if you want stranded entries to be resolvable by an eligible human instead of
  waiting for a new revision.

## Executed evidence

- `cat /proc/loadavg` showed `8.00 8.96 9.70`.
- I fetched `codex/stage-s-batch-13` into my scratchpad clone (`b13-review`) and checked out `dd7be1bf`.
- I ran `/home/samjin/miniconda3/bin/python -B -I run_models.py --seeds` from `qualification/ssds80/models`.
  - Exit 0, `seeds: OK`, `OK`.
  - `cases_gl_missing_records`: 131 cases, 131 proposed, 0 misses, 0 unreproduced refutations.
  - The log is `review/recheck-run-models-seeds.log`.
- `review/mutants.py`, unchanged, ran 9 variants (8 mutants plus the identity control). 7 were killed; m7 and m10
  changed nothing, as expected. The log is `review/recheck-mutants.log`.
- `review/probe-backward-carry.py` gave `ELIGIBLE` and `ELIGIBLE`. The log is
  `review/recheck-probe-backward-carry.log`.
- I read the full text diff `25546748..dd7be1bf` (amendment, round and model) and checked the case list.
- I read 7b-0 at `da2744d4`, §7b0-R1 and l.20-42.
- Catalogue §3.4 confirms the `HUMAN_DECISION` outcomes. The structural checks above passed, and the bundle
  verifies.

## Not examined

- Codex's `repair1-evidence/` logs. I ran my own probes and the models instead and did not diff them against its
  logs.
- The rest of 7b-0 at `da2744d4`.
- §5.10 (f) in full, beyond confirming that the draft binds to it.
- The real `content_ref` transport (SD-211) and the joining of typed questions and answers, which the amendment
  leaves to `/4` detailing.
- Production code, suites, real ledgers and PEM revalidation.

## Required answers

1. **Material findings.**
   - B1 to B5 are closed.
   - RN1: until batch 13 is built, every ACCEPT on `/4` is refused, not only UNQUALIFIED, because of 7b-0's
     repair. The batch's text should be rebound to `da2744d4` and slice 2 when it is recorded.
   - RN2: under C an eligible owner who later holds the gate can relax an agent's blocker in two recorded steps.
   - RN3: I corrected my own earlier mutant count.
   - RN4: a minor model abstraction.
   - There is no empirical scientific finding and no Serious Challenge. SC-GP-R1 remains open at its owner. No
     agents were launched; the only tools were my own probes.
2. **Realized results or gate evidence.** I ran and reviewed synthetic design-model results (the 131 proposed
   cases plus mutant reruns) and reviewed decision support for a future gate mechanism. I produced no scientific
   result and no gate evidence.
   - **Examined:** the repair diff, the models and probes, 7b-0 §7b0-R1 and its dependencies table at `da2744d4`,
     and catalogue §3.4's human-decision row.
   - **Not examined:** the items listed under Not examined.
   - **Materiality basis:** whether a finding could change whether UNQUALIFIED is reachable, who can clear a gap,
     honest coverage, what is refused meanwhile, schema compatibility, or F1.
3. **Variants.**
   - **This recheck:** one candidate model version (`dd7be1bf`), unchanged by me. Against it I ran one full
     `--seeds` run, my 9 unchanged variant readings once each (8 mutants plus 1 identity control, chosen before
     the original check to test rules stated in the amendment), and one backward-carry probe.
   - **Selection and data:** no selection among variants, no data, no held-out set and no reuse.
   - **Lineage:** the same reviewer as the `25546748` check, which ran the same 9 variants and probe once against
     the 95-case model. Nothing was delegated.
   - **Not counted here:** Codex's own four model-source versions (86, 95, then two repair versions of 131 cases).
