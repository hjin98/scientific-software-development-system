<!-- Record, verbatim apart from stripped trailing whitespace: Claude cross-family review of 8869d265..e9a3bee0; source scratch-l9-2026-11-20/7b0-slice2/review-e9a3bee0-claude.md. -->

# Second bounded review: 7b-0 slice 2a codes and core at `e9a3bee0` (range `8869d265..e9a3bee0`)

## Verdict: **NO-PASS** for slice 2a at `e9a3bee0`

The S-43 delta is largely sound:
- the five members are installed and frozen as bound, outside `MERIT_CODES`;
- `SCHEMA_POLICY` is never emitted;
- the class/coverage attribution matches S-43;
- the `/1` reader reconstructs exactly;
- both ACCEPTs stay stopped;
- the cache moves to `/23` correctly.

It still fails for two reasons:
- **B5 (new in this delta):** a pre-activation `/4` legacy REJECT path now retains different objects than baseline.
- **Earlier blockers unrepaired:** B1-B4 from `review-8869d265-claude.md` are not repaired in this range, as expected while Sol repairs them. B1 and B3 reach the new gate-code and showing code (below), so the repair recheck must cover them there.

There is no SERIOUS CHALLENGE. The conditional one on B3 from the first review (the §5.10(f) reading) stands unchanged.

Reviewer: Claude-family (Claude Opus 5.5), the same independent stance as the first review. Governing SSDP is 7.2.1.

## Authority and candidate

**Authority.** I read it from `claude/round-227`:
- Stage S batch 16: S-43, R43-1 to R43-8, and the confirmed SD-281 narrowing;
- SD-284;
- the detailing §4-§7 already bound in the first review.

The G2 revision 16 rows and catalogue §8.4 (A17) I read through S-43's own text and SD-284; I did not open those rows separately.

**Candidate.** I reviewed exactly `e9a3bee0` in my own clone (`$TMPDIR/s2a-review`, detached). The implementer's branch tip was still `e9a3bee0` when I finished. The implementer's report and handoff are data only.

## Blockers

### B5 (D4, new in `9e4a3767`): legacy pre-activation `/4` REJECT retains extra objects

**Where.** `admission/checks.py:referenced_objects`, the new transitive block. It runs on `gate_cores and available_objects is not None and kind == GATE_DECISION`. It checks the core object's self-declared `format == 'ssds-gate-core/1'`. It does not check the in-force schema or the record schema.

**Authority.**
- Coordinator disposition 2: every path that admits a schema-1 record before activation keeps the baseline result exactly.
- Detailing §3.1: `/1`-`/3` and pre-activation semantics unchanged.
- Detailing §5: REJECT gets no additional `/1` treatment.

**Executed.** Same probe on the same `GateFixture` (`ssds-rules/4`, not activated, entry schema 1). The request carries a holder REJECT whose hand-built core object claims `ssds-gate-core/1` and cites a second supplied object.

| Tree | Admitted | Core kept | Cited object kept |
|---|---|---|---|
| Baseline `8869d265` | yes | yes | **no** |
| Candidate `e9a3bee0` | yes | yes | **yes** |

The appended entry's retained objects therefore differ on a legacy path.

**Minimal repair.** Apply the transitive expansion only when the in-force schema is 2 (or only for schema-2 records). Add a pre-activation contrast and a mutant.

## Earlier blockers: reach into the new code (for the repair recheck)

- **B1 (carry seeding) reaches A09 and R43-3/4. Executed.** A BLOCKER typed against predecessor T' is admitted after the revision.
  - At T', `gate_exclusions` lists it under `OBLIGATION_GATE_MISSING_RECORDS`.
  - At T the only key is `OBLIGATION_GATE_COVERAGE`, which comes from having no witness. The root appears in neither the class rows nor the carry rows.
  - With complete witnessed coverage, U would see no exclusion from this BLOCKER.
  - The new `Carried`/`CarryCodes` tests seed carry through the old result's bound obligation. They cannot see this case.
  - The repair recheck needs a `gate_exclusions` cell for a root that names T' and is linked to T' only by its entry. Both the class and the coverage codes are owed there, per R43-3 and D §4.
- **B3 (self-attested known author) reaches R43-3 and R43-1.**
  - An owner who is the subject author or the gap asserter can RECOVER, NOT_APPLICABLE or RECLASSIFY by self-attesting. That removes `OBLIGATION_GATE_MISSING_RECORDS`.
  - The same disposition is "material drift" for `REF_GATE_SHOWING`.
  - My earlier mutant m2 (human-route asserter check removed) is still not targeted by any new test.
  - The recheck needs the owner-is-author and owner-is-asserter negatives to also assert that the class code survives.
- **B2 (step-1 co-reporting) does not reach the delta.** Step 1 is unchanged here. It is still unrepaired.
- **B4 (unactivated schema-2 entry halts).** Not reached directly. `qualify_gate_receipt` and the A12 cold replay read through the same `verify_chain`, so the recheck of B4 should also rerun `test_gate_core_slice2`.

## Focus answers

### (1) Vocabulary

**Installed as bound.** `SCHEMA2_GATE_REASONS` holds exactly the five members. `REASONS_BY_SCHEMA = {1: REASONS, 2: REASONS ∪ five}` is immutable (a `MappingProxyType`). `reasons_for_schema` refuses bool, 0, 3 and None. `MERIT_CODES` is unchanged, and `on_merits` is False for each new code, alone or mixed with a merit code.

**`SCHEMA_POLICY` has no emitter.** I grepped the source tree.

**Schema-1 refusals are unchanged by this delta.** B2's schema-1 change predates it.

**Limit (N11).** The vocabulary is declarative only. Nothing checks that an entry's or record's refusal codes are members of its schema's vocabulary. Baseline `REASONS` was not enforced either, so this is not a regression. "Schema 1 receives none" holds only through the emitters' own guards (record schema 2, `/4`, ACCEPT, plus the step-1 stop).

### (2) A09 and the R43 cells

**Expected values are owned.** They are literal tuples taken from S-43 and D §4: the five single-class contrasts; Q and REJECT negatives; the reclassification direction; a DIRECT conflict where only the original BLOCKER is in the class rows and both roots are in the coverage conflicts; CONFLICT/CARRY/BLOCKER with the same GapRef in both codes; a second unscreened carry giving coverage only; and unavailable, disputed and stale required evidence. They come from real source and Admission owners.

**My first-review N1 is now covered.** The `Carried` test asserts the carried CONFLICT class.

**Direct `Legality.codes` calls are acceptable for 2a.** Three accepted texts require the ACCEPT stops to stay in 2a:
- detailing §5: lift the stops "only after 2a ... qualify";
- the 2b row of detailing §7;
- S-43 R43-6: "no ACCEPT stop lifts here".

The report states the limit honestly. I verified that the step-7 hook exists, applies only to schema-2 `/4` UNQUALIFIED ACCEPT, and is still unreachable (an actual submitted ACCEPT gets `SCHEMA_UNSUPPORTED`).

**Owed at 2b** (none closed by these receipts):
- R43-1 through an ordinary signed ACCEPT: H0 reconstruction, then drift, `REF_GATE_SHOWING`, re-show and re-sign;
- R43-2/3/4 at a reached step 7 with otherwise admissible bases, retained in refusal entries, with record-versus-request scope;
- R43-7 reached-step precedence and multi-code retention;
- A09's positive U controls;
- the A11 fresh-U-exclusion and fresh-Q-at-P trajectory, and old U not auto-revoked;
- A12's pending old-version signed core refused `REF_OBJECT` at Admission;
- G14's positive histories.

**N12: required-evidence drift is untested.** My mutant ma drops `required_evidence` from `gate_material_projection`, and all 12 `test_gate_core_slice2` tests still pass. Detailing §5 names "required-evidence state used by §16.6" as material, so add a drift cell where only that state changes.

### (3) 2a.3

**What holds:**
- `gate_core` refuses unless schema 2 on `/4`, an exact QUALIFIED head and a digest `qualification_ref`.
- The context is the closed detailing §4 set, and the nine members are present.
- `_required_row` is a closed adapter that fails on reader drift.
- `reconstruct_gate_core` rebuilds at H0 and the frame and requires byte-equal canonical JSON.
- `qualify_gate_receipt` replays real `currentness` over the truncated prefix, requires exact witness-set keys and closed checkpoint and high-water shapes, and requires head and digest equality.
- Prior cores are referenced by digest, not re-expanded.
- The A10-A12 and G12/G14 2a cells pass at their owners.

**N13: diagnostics swallow internal errors.** `gate_reference_diagnostics` turns every `KeyError`, `TypeError` or `AttributeError` into `REF_OBJECT`. A latent bug therefore looks like a malformed core. Prefer to catch only `reconstruct_gate_core`'s `ValueError` and explicit shape failures.

**N14: S3 now names admission codes.** `gate_exclusions` lives in S3 (`missing_records.py`) but returns dictionaries keyed by the admission code names. The term-to-code mapping belongs to the Legality owner; the S3 read should return neutral terms. This is architecture hygiene, not a behaviour fault.

**N15: hand-built cores can add sources.** `_retained_edges` now follows a retained `/1` core's own `missing_records.sources` rows into P(H,T). A hand-built REJECT core can therefore add sources. That fails closed (more to examine) and is consistent with catalogue "earlier gate decisions ... with their retained cores". I note it only for the record.

### (4) Stops and cache

**Both ACCEPTs stay stopped.** The step-1 stop at engine lines 1296-1301 is unchanged. The interface prepares only REJECT; I found no ACCEPT preparation path. F1 is untouched, and no production gate path was added.

**The cache is handled correctly.** `DERIVATION_VERSION` is `ssds-derivation/23`, with `/22` retired in tests. The core context carries the derivation version, so a version bump makes a pending core fail reconstruction.

**The first-review renderer worry does not apply.** On `/4` the legacy "classification is not implemented" text is replaced, not appended.

### (5) Reach of B1-B4

See the section above: B1 and B3 reach the new code, B2 does not, and B4 reaches only indirectly through `verify_chain`.

## What I ran (my clone at `e9a3bee0`; `-B`, `PYTHONPATH=src`, the given interpreter; load 1-8; at most 3 jobs)

| Run | Result |
|---|---|
| `test_gate_codes_slice2` | 13 OK |
| `test_gate_core_slice2` | 12 OK |
| `test_fitness`, `test_sd264_ordinary_deltas`, `test_gate_lift_l7b` | 109 OK |
| `test_phase_g_7biii_replay`, `test_phase_g_7biv_replay` | 11 OK |
| Probe B5, retention, run on `8869d265` and on `e9a3bee0` | baseline does not keep the cited object; the candidate does |
| Probe B1-reach, `gate_exclusions` at T' and T | the T' class row is absent at T |
| Mutant ma: `required_evidence` removed from the material projection | survived (12 tests) |
| `grep` for emitters of the five codes | none emits `SCHEMA_POLICY` |

No full suite, no network, no real ledger, no commits. Probe files and worktrees are removed.

## Not examined

- the interface `read_gate_core` path and the CLI text change, beyond reading them;
- the evidence `provisional`/`disputed` reading against Briefing semantics, beyond the tests;
- the A12 size and cost measurements;
- the protocol and Core suites and the implementer's 262-module run (I reused neither);
- the 2b and slice-3 cells;
- A07's distinct-stakeholder leg.

## Required answers

**(a) Material findings.** B5 (new), the reach of B1 and B3 into the new code, and notes N11-N15. All are engineering and authority-conformance findings; there is no scientific finding. I launched no agents.

**(b) Realized results and gate evidence.** I reviewed realized engineering results on signed scratch fixtures: the candidate's tests, plus my probes and my mutant. I prepared no gate evidence.
- Null envelope, examined: the S-43 vocabulary, the A09/R43 cells, the 2a.3 core and receipt, the stops and the cache.
- Not examined: the list above.
- Materiality basis: the coordinator's five focus points.

**(c) Variants.** Three executed variants in this review:
- one copied-source mutant (ma);
- two probes: B5 retention, run on both trees, and B1 reach.

They were selected from the guards the focus points name, before any outcome. The data are authored fixtures with authority-owned expected values. Lineage: this one review session. The four earlier mutants and four earlier probes from the first review are counted there, not here.
