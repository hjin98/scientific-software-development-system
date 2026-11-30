<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of 222141fd and overall slice 2a verdict; source scratch-l9-2026-11-20/7b0-slice2/recheck-222141fd-claude.md. -->

# Final bounded recheck of slice 2a at `222141fd` (repair 2, range `bf500ba0..222141fd`), with the overall slice-2a verdict

## Verdicts

**Repair 2: PASS.**
- B5 is repaired.
- The B1 and B3 reach items are now covered at their real owners.
- Mutant ma is killed.
- N13 and N14 are repaired; N11 and N15 are disclosed as fail-closed.
- No other meaning changed, and keeping the cache at `ssds-derivation/24` is justified.

**Overall slice 2a (`9dbe0e2f..222141fd`): PASS. It can stand as slice 2a.** That covers:
- the code-free missing-record source and its schema-2 transition;
- the S-43 codes;
- the 2a.3 source-complete `/1` readers and adapters.

The PASS takes my three reviews together:

| Review | Result |
|---|---|
| `review-8869d265-claude.md` | B1-B4 raised |
| `review-e9a3bee0-claude.md` | B5 and the reach items raised |
| `recheck-bf500ba0-claude.md` | B1-B4 repaired |
| this recheck | B5 and the reach items repaired |

**Condition.** `PENDING-FOR-7B0-SLICE2B.md` must be amended with the carried items in the last section. In particular, **C1** (below) is a precondition that has to be owned before 2b's positive showings. It is not a defect in 2a code: the code fails closed, as the contract requires.

**No SERIOUS CHALLENGE.** C1 may become one against detailing §4's realizability, depending on what its owner decides. It is routed below, not raised.

Reviewer: Claude-family (Claude Opus 5.5), the same independent stance as before. Governing SSDP 7.2.1. I reviewed exactly `222141fd` in my own clone. The implementer's branch tip was still `222141fd` when I finished. Sol's reports are data.

## Repair-2 checks

### B5: repaired

**The fix.** In `referenced_objects`, transitive `/1` expansion now requires `record.get('schema') == 2`. Admission already binds a record's schema to the in-force schema, so only activated `/4` records reach the expansion.

**My probe, rerun.** Same setup as before: a pre-activation `/4` REJECT whose hand-built core claims `/1` and cites a second object.

| Check | Result |
|---|---|
| REJECT admitted | yes |
| Entry schema | 1 |
| Core retained | yes |
| Cited object retained | **no**, which is the baseline behaviour (it was "yes" at `e9a3bee0`) |

**The new tests (`test_gate_review2`).**
- `LegacyRetention` covers the same contrast on unactivated `/4`, and `LegacyOne/Two/Three` cover `/1`-`/3`. The legacy cases add an explicit `refs` entry so the core is retained on systems that do not infer core references.
- `ActivatedRetention` checks that activated schema 2 still retains the transitive object.
- The implementer's `b5-schema-guard-removed` mutant is recorded as assertion-killed.

**Edge case checked.** A post-activation schema-1 REISSUE of a REJECT is not expanded. That is correct for a retained historical body.

### B1 reach into A09 and R43-3/4: covered

**My probe, rerun.** The BLOCKER is typed only against T' and linked to T' only by its entry. At T, the neutral `gate_exclusions` gives `coverage`, and that coverage term carries the result's carry row with `screened: false`.

This is the right outcome under S-43:
- an unscreened carry has a null class, so it yields coverage only, never a missing-records code;
- a class exclusion arises once conflicting effective tips exist.

**Test coverage.** `test_gate_source_review_repairs.PredecessorEntries.test_b1_n3_predecessor_named_only_by_entry_is_carried_per_entry` now walks that whole trajectory:
1. OPEN BLOCKER at T';
2. coverage only at T;
3. two incompatible owner answers at T;
4. CONFLICT/CARRY/BLOCKER with the same GapRef under `missing_records`, and the root in `coverage.conflicts`;
5. the real `Legality.codes` returns both `OBLIGATION_GATE_MISSING_RECORDS` and `OBLIGATION_GATE_COVERAGE`.

The implementer's `b1-entry-seed-lost` and `n14-class-code-lost` mutants are recorded as killed.

### B3 reach into R43-3 and R43-1: covered

**Test coverage.** Two tests carry the reach, both attested and unattested:
- `HumanRelations.test_b3_owner_in_original_asserter_lineage_never_clears` (asserter leg);
- `SubjectAuthor.test_b3_recorded_subject_author_owner_never_clears` (subject leg).

Each now asserts three things:
- the root stays listed under `missing_records`;
- the real `Legality.codes` includes `OBLIGATION_GATE_MISSING_RECORDS`;
- the real `/1` material projection keeps the root OPEN and the self-attested disposition ineffective.

My m2 was killed at `bf500ba0` (unchanged here). The implementer's `m2-asserter-check-removed` and `b3-author-self-attested` are recorded as killed.

**One precision on the brief's wording.** The self-attested answer does change the showing projection. It adds an ineffective disposition row, which §4 requires to be disclosed, so it can still force a re-showing. What it cannot do is give relief. That is the correct, fail-closed behaviour.

### Mutant ma: killed

The new cell `test_gate_core_slice2.RequiredShowing.test_r43_1_required_evidence_drift_is_material` runs on a native D4 fixture:
- required evidence goes from UNAVAILABLE to holding after a real runner result and assessment;
- the authentic old core then gives `REF_GATE_SHOWING`;
- a separate step changes only `required_evidence`, holding `missing_records` identical.

My copy of ma (`required_evidence` dropped from `gate_material_projection`) now fails that cell with an assertion.

**Limit.** The fresh side is a direct S3 projection, not a newly prepared and signed core. See C1 for why.

### N11-N15

- **N11:** disclosed, unchanged. The vocabulary is declarative, as it was at baseline.
- **N13: repaired.**
  - Missing core or receipt bytes, and a non-object core, now explicitly give `REF_OBJECT`.
  - Only `ValueError` is caught. `json.loads` errors and `CanonicalJSONError` are `ValueError` subclasses (I checked), and the reconstruction and receipt owners already convert their own failures to `ValueError`.
  - Injected `KeyError`, `TypeError`, `AttributeError` and `RecursionError` from `reconstruct_gate_core` now surface (`References.test_n13_missing_data_refuses_but_owner_defects_surface`).
  - Request objects are depth- and canonicality-checked at intake, so adversarial bytes cannot turn this into a crash.
- **N14: repaired.** `gate_exclusions` returns neutral S3 terms (`required_evidence`, `missing_records`, `coverage`) with the same attributed rows, and `Legality` alone maps them to the three codes. I found no other consumer.
- **N15: disclosed as fail-closed.** `ActivatedRetention.test_n15_handbuilt_reject_core_sources_are_disclosures_not_clearance` shows a hand-built core's source becomes an unexamined source: coverage is not COMPLETE and no root is invented.

### Nothing else changed meaning; the cache stays `/24`

The production delta has exactly three parts:
- the B5 guard;
- N13 error handling in the admission-side diagnostic;
- the N14 key rename plus the Legality mapping.

None of them changes the S0 checkpoint fold, the `gate_core` output, or the `missing_records` projection. So no cached or core-bound projection changed, and `ssds-derivation/24` remains correct.

The existing expectation changes are only the S3 dictionary keys in the gate-code tests. Their Admission-code expectations are unchanged.

## Material carried item C1: native fresh showing refused by the secret detector

Sol's report discloses this, with a retained diagnostic in `codex-7b0-s2a-repair2-evidence/required-debug2.log`.

**What happens.** On the native-D4 required-evidence fixture, a fresh real `Composition.prepare('decide', ...)` after the passing assessment is refused, before retention, with `SECRET_DETECTED`.

**Cause.** The source-complete `/1` discloses the retained policy object's text, and the unchanged `admission/checks.secret_detected` flags it.

**I reproduced the trigger directly.**

| Input to `secret_detected` | Result |
|---|---|
| `/4` policy text containing a `gate_holders = ["human:SHA256:..."]` line | `True` |
| The same identity alone | `False` |
| A runner `ed25519:` key line | `False` |

**Why it matters.** A gate-bearing domain always has `gate_holders`. So whenever the policy object enters a gate's source and disclosure cone, a source-complete showing cannot be produced. That would block 2b's positive Q/U trajectories in ordinary native configurations.

I have not established how often the policy enters the cone. 2a's code is correct to fail closed here: detailing §4 keeps existing secret checks before signing, and N7 forbids lowering them.

**Owner and route.** A resolution needs one of two things:
- a decision on how public-identity policy text is disclosed, for example a typed adapter or a reference instead of raw retained text; or
- an explicit, reviewed exemption at the secret boundary.

Either option touches the detailing §4 disclosure contract or the secret-check rule. It therefore belongs to the detailing/register owner, not to a D4 workaround. If that owner finds that the §4 composition cannot be met for ordinary native gates, that is the point to raise a SERIOUS CHALLENGE to detailing §4.

**Placement.** Add C1 to `PENDING-FOR-7B0-SLICE2B.md` as a precondition for lifting the ACCEPT stops.

## Overall slice-2a judgment

**Taken together, the following hold at `222141fd`.**
- **Schema 2:** a signed READ activation with exact declarations; every schema-1 producer is routed through the in-force selector. Legacy and historical paths match baseline exactly: grammar and co-reported codes (B2), unreadable stop (B4), genesis (N5), retention (B5). REISSUE is bounded by R2N1/R2N2.
- **The finite source P(H,T):**
  - Carry is seeded per entry, with no over-inclusion (B1, N3).
  - Witnesses are exact; availability loss withdraws relief.
  - A conflicting root keeps its original class, DIRECT and CARRY.
- **Clearance:**
  - The review route requires a co-submitted REVIEW of exact T and independence of both the subject and the asserter.
  - The owner route requires current and historical ownership (N2), the explicit A14 relation (B3), and an exact typed question and answer.
- **The S-43 codes:**
  - The five members are frozen, non-merit and attributed through neutral S3 terms.
  - Nothing emits `SCHEMA_POLICY`.
- **2a.3:**
  - The `/1` reader and adapters reconstruct exactly.
  - The receipt is replayed by the real qualification owner, and retention is bounded to schema 2.
  - Showing drift is material for both source and required evidence.
- **Boundaries:** the cache is at `/24`; both ACCEPTs stay stopped, with no production gate path.

**Not established by 2a**, and correctly owed elsewhere:
- every ordinary-Admission trajectory listed in `PENDING-FOR-7B0-SLICE2B.md`;
- slice 3's consumer hand-backs.

**Additions to `PENDING-FOR-7B0-SLICE2B.md`.** The list must carry the following beyond its current text:
1. **C1** above, as a precondition for lifting the stops.
2. **N9:** settle the witness `_names` unit-versus-subject breadth at its owner before 2b's whole-subject positive cells.
3. **A07's distinct-stakeholder leg:** the S-42/SD-281 adoption-time owner is unbuilt, so this leg stays disclosed and waiting.
4. **The legacy `_independent` reach:** a recorded human author with an attestation counts as independent through `nonind` and Admission's ADJUDICATION and PLAN_ACCEPTANCE checks on `/1`-`/4`, and through offer-review acceptance on `/3`-`/4`. This is with the stakeholder. It is outside slice 2a, but it affects which human judgments 2b may treat as independent.
5. **N4:** whether Admission should refuse human-route disposition content with missing references (catalogue/detailing §6 row) or leave it ineffective, as now. This goes to the detailing owner.
6. **Inherited failures:**
   - the 2 protocol G2-YAML errors, reproduced at base and repaired on `claude/round-227`, so to be rechecked after integration;
   - the Core containment failure (an out-of-tree qualification script).

   Neither is 2a's, but both are required unexecuted checks for any combined acceptance.
7. **My R1 note:** activated step 1 drops a co-occurring `SCHEMA_RECORD` when a version code is present. Disclose it.

## What I ran (`222141fd`; `-B`, `PYTHONPATH=src`, the given interpreter; load at most 3; at most 3 jobs)

| Run | Result |
|---|---|
| `test_gate_core_slice2` (B4 reach) | 14 OK |
| `test_gate_review2` + `test_gate_codes_slice2` + `test_fitness` | 54 OK |
| `test_gate_source_review_repairs` | 21 OK |
| Probe B5 (retention) | cited object not retained on pre-activation `/4` |
| Probe B1 (reach) | unscreened carry under neutral `coverage` at T |
| Mutant ma | killed by `RequiredShowing` |
| `secret_detected` on the three C1 inputs | as tabled above |
| `CanonicalJSONError` inheritance check | subclass of `ValueError` |

No full suite, no network, no real ledger (`~/.ssds` untouched), no commits. My probe files and worktrees are removed.

## Not examined

- Sol's 264-module run, protocol comparison and 8-mutant campaign. I spot-relied only on recorded mutant identities, not reruns.
- How often the policy object enters gate cones (C1).
- `/1`-`/3` end-to-end `_independent` reach.
- All 2b and slice-3 cells.

## Required answers

**(a) Material findings.**
- B5 is repaired, and the B1/B3 reach is covered.
- ma is killed, and N13/N14 are repaired.
- C1, a carried native-showing realizability limitation routed to the detailing/register owner.
- The overall slice-2a PASS, with the pending-list additions.

These are engineering and authority findings; nothing scientific. I launched no agents.

**(b) Realized results and gate evidence.** I reviewed engineering results on signed scratch fixtures and prepared no gate evidence.
- Null envelope, examined: the repair-2 delta, the B1/B3 reach, N11-N15, the cache, `test_gate_core_slice2`, and the C1 trigger.
- Not examined: the list above.
- Materiality basis: the coordinator's checklist and the overall slice-2a question.

**(c) Variants.** Five executions in this recheck: probe B5, probe B1, mutant ma, the C1 detector check and the `CanonicalJSONError` type check. They were chosen to recheck my earlier findings and Sol's disclosed limitation, before seeing any outcome. The data are authored fixtures with authority-owned expected values. Lineage: this one review session. Earlier variants are counted in earlier records, which across the slice total 8 + 3 + 6 executions.
