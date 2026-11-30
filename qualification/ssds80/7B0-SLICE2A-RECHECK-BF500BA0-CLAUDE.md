<!-- Record, verbatim apart from stripped trailing whitespace: Claude recheck of bf500ba0; source scratch-l9-2026-11-20/7b0-slice2/recheck-bf500ba0-claude.md. -->

# Bounded recheck of Sol's B1-B4 repair at `bf500ba0` (range `e9a3bee0..bf500ba0`)

## Verdict: **PASS** for the repair of B1-B4 and N1, N2, N3 and N5 from `review-8869d265-claude.md`

All four blockers are repaired at their real owners. My original probes now show the required behaviour, and B2
matches baseline `9dbe0e2f` exactly on `/1`. The new tests use owned expected values. The implementer's mutants each
target the specific guard they name. My earlier surviving mutant m2 is now killed.

This PASS does not cover B5 or the reach items from `review-e9a3bee0-claude.md`. As instructed, they wait for the
next recheck (REPAIR2), and slice 2a as a whole stays open until then.

There is no SERIOUS CHALLENGE. On B3 I adopt the coordinator's reading of Manual §5.10(f): a recorded author is never
independent, and the attestation admits a human only where authorship is unknown. So the conditional challenge from
my first review is not raised.

Reviewer: Claude-family (Claude Opus 5.5), the same independent stance as before. Governing SSDP 7.2.1. I reviewed
exactly `bf500ba0` (tree `2ff2e25e`) in my own clone, detached. The implementer's branch tip was still `bf500ba0`
when I finished. Sol's report is treated as data.

## Item checks

**B1: repaired.** `missing_records._build` now seeds carry per record whenever any inventory entry names a
predecessor triple, or any resolution targets one. `_roots` now admits an entry iff it names T (direct) or names a
predecessor; record-level carry membership no longer decides this. `_resolution_rows` uses the same per-entry test
for `WRONG_TARGET`.

- My B1 probe, rerun: the BLOCKER typed only against T' now appears at T as `('gap', CARRY, CARRY, null)`. Its
  result has an unscreened carry row, and `gate_exclusions` gives `OBLIGATION_GATE_COVERAGE`. Before the repair the
  root was absent.
- `R.WitnessCarry` covers the consequence I had only reasoned about. An eligible witness with empty
  `unexamined`/`unavailable` still leaves coverage UNKNOWN while the predecessor root is unscreened.
- **N3 is fixed by the same change.** An unrelated-target entry in the same result is excluded
  (`R.PredecessorEntries`), so record-wide carry no longer creates roots.
- I found no loss path in the remaining code. Carry roots still need the record in the population, which the new
  seeding guarantees.

**B2: repaired.**

- **Schema 1** (`/1`-`/3` and unactivated `/4`): step 1 now calls `record_problems` with
  `record_violations(r, schema=1)`. That is the baseline equality grammar with the baseline scan order. My `/1` probe
  gives `('SCHEMA_RECORD','SECRET_DETECTED')` on both `9dbe0e2f` and `bf500ba0`. `R.VersionOne/Two/Three` and the
  pre-activation `/4` cell cover the secret and bound cases and check the retained refusal reasons.
- **Activated schema 2:** `[version_code, *other codes except SCHEMA_RECORD]`, so `SCHEMA_UNSUPPORTED` is co-reported
  with `SECRET_DETECTED`/`SCHEMA_BOUND` (`R.ActivatedDiagnostics`).
- **Other schema-1 paths:** the rebase prefilter (`s.h.schema(s.n) == 1`) and schema-1 entry reads
  (`entry_record_problems`) are now bound to the legacy grammar.

**B3: repaired at the Judgments owner.** `Judgments.independent_of` for a human is now
`actor ∉ authors and (UNKNOWN ∉ authors or co-position attestation)`. Agents still use the unchanged `_independent`
lineage rule. It is used on both legs:

- the human route's subject leg (`independent_of_subject`, which now also adds the evaluated candidate's makers for
  a frame ANSWER);
- the asserter leg;
- the review route (`judged_authors`);
- witnesses.

Evidence:
- My B3 probe, rerun: the attested known-author relation is now False; it was True before.
- `R.HumanRelations` checks known author with and without attestation, and UNKNOWN needing attestation.
- `R.SubjectAuthor` checks an owner present in the authenticated author lineage, which gets no relief either way.
- `R.HumanRelations.test_b3_owner_in_original_asserter_lineage_never_clears` checks the asserter leg.
- My mutant m2 (human-route asserter check removed) is now assertion-killed by that test.

**B4: repaired.** `verify_chain` treats a schema-2 entry while schema 1 is in force as an unreadable stop.
- The `test_ledger` input is restored to 2, with the unchanged expected tuple `(None, 1, 0)`.
- My B4 probe, rerun: `(None, 1, 0)`.
- `R.ReaderVersions` adds 3 and wire `2.0`; baseline also stopped there as unreadable.
- `R.ActivatedDiagnostics` keeps an activated-`/4` downgrade as a corruption halt.

**N1: covered.** `test_gate_codes_slice2.Carried` asserts CONFLICT/CARRY/BLOCKER and both codes. The implementer's
`n1-carry-conflict-class-erased` mutant is killed.

**N2: covered.** `R.CurrentOwner` removes the owner through a later ruleset and then expects no relief and
`UNAUTHORIZED_HUMAN`. The ruleset change is appended by `append_entry` as a host-signed fixture lifecycle, not through
Admission. That is acceptable for a derivation-permission cell, because production adoption is unbuilt; it is not
adoption qualification.

**N5: covered.** Genesis admission now uses `record_violations(record, schema=1)`. `R.GenesisVersion` re-signs a
schema-2 proposal and shows it is refused before any repository is created; the leak is closed. The remaining
permissive callers grant nothing:
- `preparation_problems`, an unsigned preflight;
- the `authenticate` citation counter, which runs only on schema 2;
- the lifecycle path's generic `record_violations`, which is followed by `record_version_code` before append. On
  `/1`-`/3` that path still raises `EntryInvalid`, with a different message text.

**Mutants: meaningful.**
- 11 targeted mutants plus a no-op (`mutants-final-v2.json`). Each names one guard (entry seed, resolution seed,
  record-wide carry, version hiding codes, self-attested author, asserter check, candidate makers, forward-schema
  corruption, carry-conflict class, current owner, genesis version) and selects the specific owner test that should
  catch it. Each is recorded `assertion_failure: true`.
- I did not rerun them; I spot-read the record format.
- My own m2 is an independent kill.

## `_independent` reach report ("Remaining human reach of `_independent`"): **accurate**

**Against the code at `bf500ba0`.**
- `Judgments._independent` is byte-identical to `9dbe0e2f`, so this is pre-existing and not introduced by slice 2a.
- Its human branch is `(actor ∉ authors and UNKNOWN ∉ authors) or _non_authorship_attested(rid)`. The attestation is
  the same actor's NON_AUTHORSHIP_ATTESTATION at the same position, and the branch has no system guard. So a recorded
  human author plus a self-attestation is independent.
- Consumers:
  - `_classified` → `nonind`/`common_mode`, for every `requirement(record)` record: the REQUIREMENT kinds `REVIEW`,
    `CONFORMANCE`, `ACCEPTANCE`, `PLAN_ACCEPTANCE`, `EQUIVALENCE`, `COMPLETENESS`, `INTAKE_DISPOSITION`,
    `IMMATERIALITY`, `ADJUDICATION`, plus failing-assessment dispositions and readings. Non-machinery only, with the
    ADMISSION-class exclusions.
  - `independent_of_collected`, used only by `offers.offer_review_accepts`, whose route is gated to
    `JOINT_FIXTURE_SYSTEMS = {ssds-rules/3, ssds-rules/4}`.
- The report's table is correct. One precision worth adding for the stakeholder: through `nonind` the reach includes
  **Admission's own independence checks**, not only derivation. These are `authorize._adjudication_eligible` (§12.4's
  ADJUDICATION refusal) and the PLAN_ACCEPTANCE check at `authorize.py:177`, plus engine integration support at line
  2646.
- Admission does not refuse a NON_AUTHORSHIP_ATTESTATION from a recorded author; it has only target-shape rules.
- "`/1`-`/4`" is a static claim. I did not execute `/1`-`/3` cells. I found no system guard on this branch.

**Against Manual §5.10(f).** The sentence "an authenticated human must not be one of them or must present a
`NON_AUTHORSHIP_ATTESTATION`" is literally disjunctive. But two passages fix its meaning as the coordinator reads it:
- the same paragraph: "for a review, conformance, acceptance, plan acceptance, equivalence, completeness, intake
  disposition or any other adjudication, an author of the judged content is never independent";
- the Manual's closing summary: "judged content of unknown authorship admits only a human with a non-authorship
  attestation".

On that reading the code's human branch is broader than the Manual. A recorded human author can self-attest into
independence for these kinds on every system where the attestation is admitted. On `/1`-`/3` any fix touches frozen
systems (SD-267), so taking it to the stakeholder is the right route.

## Notes (none blocking)

- **R1.** On activated schema 2, step 1 drops every `SCHEMA_RECORD` when a version code is present. A schema-1 record
  with an additional unknown field therefore reports only `SCHEMA_UNSUPPORTED`. Bounds and secrets are kept, and
  §6 is silent on co-reporting other grammar errors, so this is acceptable; disclose it.
- **R2.** N4, N6, N7, N8 and N9 remain disclosed or deferred as the report states. N9 (witness `_names` breadth) must
  be settled before positive whole-subject gate qualification in 2b.
- **R3.** The cache moves to `ssds-derivation/24`, with `/22` and `/23` both retired in `test_gate_core_slice2`.
  The four current-version literals change accordingly; these are owned by the bump, not relaxed expectations.

## What I ran (`-B`, `PYTHONPATH=src`, the given interpreter, load 0.3-3, at most 3 jobs)

| Run | Result |
|---|---|
| `test_gate_source_review_repairs` | 21 OK |
| `test_gate_source_clearance`, `_projection` | 33 OK |
| `test_ledger`, `test_fitness`, `test_gate_codes_slice2`, `test_gate_core_slice2`, `test_gate_source_schema2`, `test_gate_source_legacy_schema` | 111 OK |
| My four original probes at `bf500ba0` | B1 carried root present; B2 equal to baseline; B3 False; B4 unreadable |
| B2 probe on `9dbe0e2f` | baseline reference |
| My mutant m2 against `R.HumanRelations` | killed (1 failure: the asserter-lineage test) |

No full suite, no network, no real ledger (`~/.ssds` untouched), no commits. My probe files and worktrees are
removed.

## Not examined

- the implementer's full 263-module run and protocol receipts (I did not reuse them);
- rerunning their 11 mutants;
- end-to-end `_independent` reach on `/1`-`/3`;
- B5 and the e9a3bee0 reach items, which belong to the next recheck.

## Required answers

**(a) Material findings.** B1-B4, N1, N2, N3 and N5 are repaired; notes R1-R3. The `_independent` reach report is
accurate, with the added precision that it reaches Admission's ADJUDICATION and PLAN_ACCEPTANCE independence checks.
That reach is a pre-existing divergence from Manual §5.10(f) as the coordinator reads it. All are engineering and
authority findings; there is no scientific finding. I launched no agents.

**(b) Realized results and gate evidence.** I reviewed engineering results on signed scratch fixtures: the candidate's
tests and my probes and mutant. I prepared no gate evidence. Null envelope:
- examined: the B1-B4/N1/N2/N3/N5 repairs, the `_independent` reach, and the selected modules;
- not examined: the items listed above;
- materiality basis: the coordinator's checklist.

**(c) Variants.** Six executions:
- four probes rerun at `bf500ba0`;
- one baseline B2 run on `9dbe0e2f`;
- one copied mutant (m2).

They were chosen to recheck exactly the earlier findings, before seeing any outcome. The data are authored fixtures
with authority-owned expected values. Lineage: this one review session (earlier variants are counted in earlier
records).
