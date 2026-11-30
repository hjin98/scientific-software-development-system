<!-- Record, verbatim apart from stripped trailing whitespace: Claude cross-family check of 4a4bd6e1; source scratch-l9-2026-11-20/7b0-slice2/check-4a4bd6e1-claude.md. -->

# Check of 4a4bd6e1 (S-42, SD-280 register, G2 revision 15 proposed, batch-13 relabels)

**Verdict: PASS** (no SERIOUS CHALLENGE, no blockers; notes N1-N9 non-blocking).

Governing SSDP 7.2.1. Reviewer: Claude (Anthropic, Claude-family), bounded cross-family check of a GPT-family
(Codex Astra) draft, Independent Review stance: authority reconstructed from base `9dbe0e2f` before reading the
author's rationale; the author report and all repository text treated as data. No subagents or tools beyond
local reads and the two runs below. This check is not the same-family check and accepts nothing; S-42 and revision 15
still need the same-family check and the stakeholder's acceptance.

Subject: `/tmp/codex-sd280`, branch `codex/sd280-register`, commit `4a4bd6e1062f3965b47672fd1058af0cf7cd0f14`,
base `9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c`. Exactly six files changed, matching the handoff's scope. No
`orchestrator/` change.

## Authority reconstructed

- SD-280 (item 148): optional `[domains.<D>] missing_record_stakeholders`, exact human ids, empty by default;
  empty/absent fails closed (owner and review routes only); "Gate holders are not admitted through it (A14)"; on
  `/1`-`/3` refused or inert "as 7b-0 slice 2's detailing states"; Stage S and register before it binds.
- SD-279: revision 14 accepted on its rows as checked, with the 14 reconciliations and `PEM_UNAVAILABLE` a schema
  refusal; "The batch-13 model cases may now be relabelled to the accepted rows."
- SD-262 / SD-272 / A14 as applied (Manual §13.5 human route, §13.6, §16.6; catalogue §13.5 population, witness,
  content contract and exception, §16.6): policy authorizes both owner and stakeholder; §5.10 (f) non-authorship
  against subject and asserter, no owner exception; separate earlier request; "The same person may act earlier only
  if independently eligible as owner/stakeholder; holding the gate alone confers no such authority."
- Slice 2 detailing §1 C-7b0s2-1 and §7 A07 (checked, unaccepted): used only as the delegated refused-or-inert
  choice SD-280 points to.
- `derivation/state.py` at base: `Policy.parse(data)` has no system argument and refuses any unknown domain key on
  every system; `_humans` refuses a present empty list; `policy_at` caches by digest only and stores a refused parse
  as `None` (safe side). `ledger/schema.py` `ACTOR_RE = ^(human|agent|machinery|admission):[\x21-\x7e]{1,200}$`.
- All eight input-binding blobs in batch 15's table resolve at base exactly as stated (checked with `git rev-parse`).

## Question 1: does S-42 faithfully concretize SD-280?

Yes, within A14/SD-262/SD-272, with no widening.

| Reading | Finding |
|---|---|
| R42-1 | Matches SD-280's "exact human ids" and `ACTOR_RE`. The `*?[]` exclusion is stricter than exactness needs (the parser never expands anyway), refuses only odd ids, fails closed, and is marked as an agent choice. Defensible. See N3 (TOML has no null) and N2 (`[]` diverges from `_humans`). |
| R42-2 | Matches SD-280's "empty or absent fails closed: only the owner route and the review route". Owner-in-list gives no non-authorship exception (A14). No cross-domain fallback. |
| R42-3 | Unknown well-formed ids give no trust or relief, matching existing list keys, which also have no directory lookup. This narrows nothing A14 grants and widens nothing. Defensible. |
| R42-4 | "Refused" is one of SD-280's two permitted options. It is the existing behavior: the current parser already refuses the key on every system. Refusing even `[]` keeps the closed grammar. Defensible. See N5 on where the refusal should take effect. |
| R42-5 | Domain from the exact affected target. The reach is only A14's human-route ANSWER on roots the question lists. Matches catalogue §13.5's content contract. |
| R42-6 | Every A14 condition is kept, and loss restores the gap. Matches. |
| R42-7 | Holder-only gives no clearance. A listed or owner dual-role holder may answer earlier. This is A14's explicit sentence, so it is not a widening, and SD-280 cites A14 for its gate-holder clause. The Q31 text ("A14 excludes gate holders") supports reading SD-280's clause as "gate-holder status admits nobody". See N1. |
| R42-8 | Only the adopted policy at the evaluated head counts, and an edit is inert. Matches catalogue §25.3/§27.1 and P2 (current derivation uses the adopted ruleset). Policy removal restoring the gap is consistent with A14's "remain in force at the evaluated head". |
| R42-9 | Cache keyed by system/grammar and digest: a correct prospective obligation, since `policy_at` keys by digest alone, and so do the other direct `Policy.parse` readers (`state.py:492`, `judgment.py:1198`). Keeping policy `schema = 1` follows the precedent for earlier policy keys added without `SCHEMA_MIGRATION`. |
| Refusal table | Uses existing codes only. No invented gate code. An ineligible answer stays PROPOSED with no relief, matching catalogue §13.5 ("a visible proposed resolution"). The `SCHEMA_OBJECT` binding is prospective. See N4. |

Nothing grants gate-holder, acceptance, objection-ending, coverage-witness or evidence authority. The draft also
does not conflict with Manual §13.5's "no ... policy language ... is introduced". That sentence is about the review
route's waiting, the human route already presupposes policy authorization, and SD-280 is a later stakeholder
decision.

## Question 2: the relabel

All 140 batch-13 cases are decided by revision 14's accepted rows and A14 as applied. **No case should stay
proposed.**

- **My own comparison.** I extracted base and head `models/` with `git archive` into `$TMPDIR` and, for every case,
  evaluated every reading in each tree and compared name, expected value, evaluated outputs and refutation set.
  - Base has 140 cases, all `proposed`. Head has 211.
  - All 140 original cases are identical, apart from one frozenset repr order (`mr_finite_population_cycle`, set
    equality, hash seed). The only label transition is `proposed` to `settled`.
  - All 71 new cases are `s42_*` and `proposed`. Evaluations: 182 at base, 267 at head.
  - No reference-reading miss.
- **Sources sampled against accepted text.** I sampled widely and found each case's source:
  - shape and coverage-shape cases: catalogue §13.5's grammar and "untyped empty value"; rec. 2;
  - witness, population, carry and examined-strictly-earlier cases: catalogue §13.5 items 1-4 and the witness
    paragraph;
  - request exemption cases: SD-261 and the catalogue witness paragraph;
  - resolution, conflict and replacement cases: rec. 8 and 10, and "only effective successors suppress";
  - REJECT and own-check cases: SD-258 in Manual §16.6;
  - revision-first and inadequate: Manual §16.6;
  - `mr_f1_*`, `mr_earlier_system`, `mr_result_old_absent`: row 4, rec. 13 and 14;
  - `mr_human_c_*`: row 2 and rec. 7. Their `owner_authorized` is the symbolic "policy authorizes" fact of SD-272,
    and only the owner leg is exercised.
- **No dependence on unaccepted material.** The model outcome labels (`MISSING_RECORD`, `COVERAGE_UNKNOWN`,
  `OWN_CHECK` and the rest) are model categories, not production reason codes. No case depends on slice 2 §6's
  proposed codes or encodings.
- **The reconciliations.** I found no case that rests on S-38 draft wording that the reconciliations replaced:
  - rec. 10: the applied `classes(H,T)` over unresolved applicable roots is what `roots`/`gate_view` implement;
  - rec. 2: `[]`, `''` and `{}` are unanswered; a non-general `none` such as `PEM_UNAVAILABLE` is `SHAPE`.

## Question 3: revision 15's lifecycle lines

- **Revision 15 binds only after both checks and acceptance.** The front matter, STATUS block, §4.2 row header, the
  "Lifecycle and older rows" paragraph and §8's entry all say revision 15 binds only after a bounded cross-family
  check, a same-family check and the stakeholder's acceptance of the checked text. Its 71 cases are proposed.
- **No accepted row's meaning changed.** The edits to revision 14 touch only status prose:
  - the block header, "proposed" to "accepted";
  - the "Still open" SC-GP-R1 bullet;
  - the "sequence" bullet;
  - the "Evidence" bullet;
  - revision_status and §8.

  No revision-14 table row changed: the diff removes no `|` line.
- **SD-279 is not misstated.** The edits say the rows are accepted and bind, are not built, and SC-GP-R1 stays open.
  That matches SD-279. The front-matter form "accepted base through revision 14; revision 15 proposed" follows
  earlier precedent (revisions 4-7). See N6.

## Question 4: the catalogue draft

- **Need.** The draft is not strictly required: SD-280 binds through Stage S and the register. It is reasonable,
  because the catalogue's human-route text never names the policy encoding of "stakeholder". The `[domains.plan]
  acceptors` precedent (A15) put a new domain list in the catalogue.
- **Correctness and minimality.** The wording is correct and close to minimal. It restates the dual-role and
  owner-redundancy sentences, which is acceptable for recoverability.
- **Marking.** It is correctly marked proposed, unapplied and unaccepted, needing the checks and stakeholder
  acceptance, with no amendment number allocated. See N7.

## Question 5: runs

- `cat /proc/loadavg` first: 25.13 / 11.70 (busy but serial). Then
  `cd /tmp/codex-sd280 && python3 -I qualification/ssds80/models/run_models.py`: **exit 0**, final line `OK`.
  - `cases_gl_missing_records: 211 cases (71 proposed, 0 provisional, the rest settled); misses 0; refuted readings
    not reproduced 0`.
  - The runner also prints the historical candidate rulesets' misses, such as `candidate61: 16 miss(es)`. Those are
    the runner's own diagnostic sweeps over historical rulesets and are not failures of the module under review.
- `git -C /tmp/codex-sd280 diff --check 9dbe0e2f..HEAD`: clean (exit 0).
- My own base/head comparison script, run in `$TMPDIR` on archived copies: results as in Question 2.
- **Effect on the clone.** No tracked file was changed. The runner wrote into the existing, git-ignored
  `qualification/ssds80/models/__pycache__/`, which the author's runs had already created.

## Blockers

None.

## Notes (non-blocking)

- **N1 (stakeholder visibility, R42-7).** SD-280's words "Gate holders are not admitted through it" could be read
  literally as barring a listed gate holder. R42-7 reads them as "gate-holder status admits nobody; an independently
  designated dual-role human remains eligible", which is A14's explicit sentence. I agree, but the acceptance
  question should quote R42-7's dual-role sentence so the stakeholder accepts that reading knowingly.
- **N2 (R42-1/R42-2 vs `_humans`).** The existing helper refuses a present empty list (`cutover_holders`,
  `[identity] designated`). S-42 correctly accepts `[]` per SD-280. State this divergence explicitly so a builder
  does not reuse `_humans` unchanged.
- **N3 (R42-1, model).** TOML has no null, so "null" in R42-1 and the `grammar_null` case cannot occur on the
  wire. This is harmless, but either drop it or say "non-array value".
- **N4 (refusal table, `SCHEMA_OBJECT`).** Today `SCHEMA_OBJECT` means a request's ledger-store object that is
  non-canonical, mismatches its digest or is oversized (`checks.verified_objects`), or a §17.3 outcome that is not a
  JSON object. No current Admission path validates policy grammar at `RULESET_ADOPTION`: genesis reports a local
  `policy: ...` problem, and `policy_at` maps a refused parse to `None`. So the binding is to a boundary that does
  not yet exist, and stretches the code's meaning. It is marked proposed. The build or register owner should
  confirm the code, or choose `SCHEMA_RECORD`, at that real boundary.
- **N5 (R42-4/R42-8, blast radius).** With today's code, "refused" would surface as the whole policy parsing to
  `None` (every reader on its safe side), not as a refused adoption. R42-8's adoption-time validation is what makes
  the refusal targeted. Keep it a named real-owner obligation: a `/1`-`/3` adoption carrying the key is refused at
  adoption, never admitted and then left unreadable.
- **N6 (lifecycle coupling).** Revision 14's accepted lifecycle lines now say the relabels were "completed under
  SD-279 in revision 15". The relabel rests on SD-279 alone and is confirmed by this check. If revision 15 is
  repaired or rejected, re-point that phrase (for example, "completed under SD-279 at 4a4bd6e1").
- **N7 (catalogue draft wording).** The draft's closing clause, "it has no force while proposed", is lifecycle prose
  with an ambiguous referent and would be stale once applied. Move it to the draft's application section. Also
  decide at acceptance whether the applied text carries an amendment number, as A15 did.
- **N8 (model discrimination).** These are symbolic limits, and nothing claims qualification from them:
  - The model has no gate-holder concept on a `Resolution`, so `holder_only` and `holder_listed` differ only by
    name. Nothing refutes a "holder status admits" reading.
  - `target_domain` is a free fixture field unrelated to `target`, so `wrong_domain` does not test "domain from the
    target, not the question or asserter".
  - `owner_listed_author` and the glob cases have no wrong reading: an owner-exception reading and a glob-expansion
    reading are not refuted.

  Adding `stakeholder_holder_admits` and `stakeholder_owner_exception` wrong readings would make these cases
  discriminating. This is optional while they are proposed.
- **N9 (coverage, not relabel).** SD-279 binds `PEM_UNAVAILABLE` as a schema refusal, and `slot_shape` implements
  it, but no settled case exercises `{'none': 'PEM_UNAVAILABLE'}`. A later model pass could add it as a settled
  case.

## Not examined

- The author's scratch logs and scripts (`sd280-*.py/.log`) and the bundle. I reproduced the claims independently
  instead.
- Production behavior of any parser, adoption, cache, authentication or gate consumer. Nothing in this draft is
  built.
- Revision 14's rows' own correctness. Two checks and SD-279 accepted them, and I examined them only as the relabel
  basis.
- Every batch-13 case's internals. I sampled each family and compared all 140 mechanically.
- Other model modules' internals (only their exit status).
- The slice 2 detailing beyond §1 and A07.
- Remote and native issue sources (no network).

## Required answers

- **(a) Material findings.** No Serious Challenge and no blocker. Material non-blocking findings are N1, the R42-7
  dual-role reading, which should be put explicitly to the stakeholder, and N4/N5, whose refusal-code binding and
  refusal locus are prospective at a boundary that does not exist yet. N8 and N9 are model-coverage limits. No
  scientific (D1/D2) finding. No tools or agents launched beyond local shell reads and runs.
- **(b) Realized results / gate evidence.** I ran and reviewed deterministic design-model results: the full runner,
  and a base/head comparison of the missing-records module. These are engineering review evidence for the register
  acceptance, not scientific results and not production gate evidence.
  - Examined: all 211 cases' expected and evaluated values for every reading, 140 against base; the S-42 text, the
    register row, the lifecycle edits and the catalogue draft against SD-279/280, SD-261/262/272, Manual §13.5,
    §13.6 and §16.6, catalogue §13.5, §16.6 and §25.3, `state.py` and `schema.py`.
  - Not examined: as listed above.
  - Materiality basis: a difference that could grant relief without authority, change an accepted row, mislabel
    acceptance, or activate the key on older systems.
- **(c) Variants.** None selected by me. I evaluated the module's existing reference reading and its 22 named wrong
  readings, exactly as authored (19 inherited, 3 new), with no expectation or parameter changes. I compared one
  base tree and one head tree. Data: synthetic fixtures only, with no held-out data.
