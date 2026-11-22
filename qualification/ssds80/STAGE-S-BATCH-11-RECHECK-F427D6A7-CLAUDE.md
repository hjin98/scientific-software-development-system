# Bounded same-family recheck of Stage S batch 11, revision 4, at `f427d6a7`

Reviewer: Claude (Anthropic family), acting as a D3 reviewer under `source/roles/software-design/SKILL.md`. I checked
revisions 0 to 3 before this one. Governing SSDP 7.2.1.

- **Scope:** `2a7b6087..f427d6a7`, that is `e70619a7` (the model) and `f427d6a7` (the text). Revision 4 answers
  Codex's GPT-family review of `2a7b6087` (`CODEX-BATCH-11.md`: B1-B4, N1-N3).
- **Standing:** AI-asserted review evidence, not stakeholder acceptance.
- **Limits:** no real ledger, no network, no commits.

## SERIOUS CHALLENGE

None new. SC-SX-1 and SC-SX-2 are unchanged and still hold.

## Verdict: PASS

Each of Codex's findings is closed faithfully. "When rows bind" and the decision boundary are true. The model's new
features compute what the text says. Two notes follow: a test gap and a disclosure. No blocker.

## Codex's findings

| Finding | State | Basis |
|---|---|---|
| B1 (C's minimum) | closed | C and row 3 now state the owner's minimum: "a `content` entry on every unit of `W` for the target's type ... retained work included (Manual §5.10 (b))". The helper is D4's, read in the admitting state, and every discharge consumer reads the same set. The defect itself is routed as F-W1, a pre-existing wrong discharge outside SD-237's strand family; that classification is correct for the defect as it stands. The claim that fixtures carry the minimum is corrected (`ItemLevelBuild.part_verdict`). The model gets `covers_retained` and `W_full`. `c_refuses_a_review_missing_ws_retained_units` refutes `built` and `C_delta` (`['r1'], DISCHARGED`) and expects `[]`, `OPEN`. `discharge_reads_the_same_w_as_admission` is present. |
| B2 (A2 and Manual §10.3) | closed | C + A2 and A2 alone are now Manual questions, each with its sequencing ("its A2 part binds only after a Manual §10.3 amendment"), in design A2, C67 and row 3. The literal A1 and A3 are explained by the same boundary. |
| B3 (D's latch model) | closed | `_d_latched` replays the end condition over `state.history` plus the current state, and stays latched once it held. Codex's four-state trajectory now gives no end (`codex_d`: `none`, `DISCHARGED` under `D_route`). The counter-challenge history ends and stays ended. Revision 3's flag reading is the refuted `D_flag`. Row 1's option D says "latched once that condition has held at some state". |
| B4 (row 1 and SD-227) | closed | Row 1, invariant (ii) and B's formula separate two cases. Where an open challenge is the review's sole defect, it is a wait, and an otherwise-qualifying review suppresses its siblings. Where the review also fails a basis, context or SD-227 term, it is lost and suppresses nothing. Codex's stale-plus-blocked-and-drifted state is a case, giving `REVALIDATE(R1, R2)` then `DISCHARGED`, and matches the built code. The model encodes this through `lost` and `qualifies` in the short-circuit. |
| N1 (superseded answer, revoked successor) | closed | The member is in the table. B-i revalidates the unsuperseded lost successor, which the text, design B, row 2 and the tests owed all state. The model case gives `REVALIDATE(R2)` then `DISCHARGED`, with `built` and `Bi_first` refuted (stranded). |
| N2 (C68's P2 example) | closed | The example now excludes R2's judge only. `c68_table` pins `P2_r1_r2_pick` as `r1` under `prefer`. |
| N3 (status) | closed | The YAML status and the batch header are refreshed. "Cannot pass by any derived route" now appears in both places. |

## The binding conditions

- **When rows bind.** Exactly one recommended branch waits for a Manual amendment: C66 (b), on Manual §10.2. Two
  alternatives would wait the same way: C68's exclusion on Manual §5.10 (f), and C67's A2 alternatives on Manual
  §10.3. That is true.
- **Recommended C on W.** It stays a register row on the register's §4.3 row under Manual §4.2, §4.3 and §5.10 (b).
  Codex also found no new Manual requirement here.
- **Decision boundary.** "One recommended branch is a Manual question" is true, and the list now includes C67's A2
  alternatives.

## Executed evidence

- **The model suite.** `run_models.py --seeds` at `f427d6a7` is OK. `cases_gl_review_x` has 50 cases (19 settled, 31
  proposed), 0 misses, and 33 refuted readings, all reproduced. Its output differs from `6b29a3b0`'s only in that
  module's line.
- **Repository checks.** `finding_inventory_check.py` reports 0 absent. `git diff --check 2a7b6087..f427d6a7` is
  clean. The draft copies of the model and the cases are byte-identical to the committed files.
- **The author's 45 mutants.** 42 are killed and 3 survive: the no-op, `refused_ignores_answer` and
  `separate_revoked_clause`. The output is identical to `draft/mutants-r4.txt`.
- **My 19 mutants, re-targeted** (`check-54ae4564-work/mutants_check_r4.py`). All 19 are killed. Four needed
  re-targeting:
  - `item_level_stale_not_lost` now acts on `live`.
  - `C_refuses_adverse_too` now acts on `_cov_adm`.
  - `A2_skips_adverse_too` now passes the `state` argument.
  - The D mutant is now "replay reads the current state only". It is killed by `c65_table`.
- **Six new mutants of my own for revision 4.** Five are killed:
  - a `BLOCKED` drifted review still suppressing its siblings;
  - W ignored at discharge;
  - W ignored at admission;
  - `live` ignoring supersession;
  - a superseded review counted current.

  One survives: superseded reviews counted in B's `passing` (RN8).

## Notes

- **RN8 (test gap). The transformation-level "over unsuperseded passing reviews" clause is undiscriminated.** Row 1
  and B's formula now say the clause applies "over unsuperseded passing reviews". No case puts a superseded review
  on a pending candidate, so my `R4_superseded_counted_in_passing` mutant survives.
  - **Why it matters:** with R1 superseded by its author's R2 and R2 then revoked, counting R1 would make it "another
    qualifying, not lost" review. It would then suppress `REVALIDATE(R2)` and strand the candidate.
  - **Fix:** add N1's history at transformation level as a case. The built `_review_revalidations` already excludes
    superseded reviews.
- **RN9 (disclosure). F-W1's repair will add a family member.** If F-W1 is repaired fail-closed, as NF-1 was, it will
  most likely create a member of SD-237's family before C is built.
  - **The predicted member:** `_qualifies` reading all of W makes a review that misses retained W answer `REVIEW(X)`
    and discharge nothing, and a covering re-review is then refused `OBLIGATION_ANSWERED`. That is F1's P3 on
    retained units, the same pattern by which NF-1's repair created the item-level twin.
  - **What needs saying:** the batch is right that F-W1 is not a member today. It should name this predictable
    member, which C on W closes once built, so that F-W1's repair record and the C69 and L10 disclosures carry it.
  - **Process:** whether a fail-closed F-W1 repair is "further additive repair" under SD-237 is the F-W1 repair's
    call; the NF-1 precedent passed both families.

## Not examined

- F-W1's repair itself;
- Codex's two probe histories (`probe_codex_batch11`), which I did not re-run; they live under Codex's `/tmp`
  scratch;
- the code path of an R1 tightening;
- the `DECLINE` continuation;
- anything outside `2a7b6087..f427d6a7`.
