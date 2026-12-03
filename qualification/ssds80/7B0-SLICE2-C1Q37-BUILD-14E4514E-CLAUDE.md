<!-- Record, verbatim apart from stripped trailing whitespace: Claude build (1), C1 option A and the /4 independence repair, composed with the genesis scan at 14e4514e; source scratch-l9-2026-11-20/7b0-slice2/CLAUDE-C1-Q37-BUILD.md. -->
# Build (1): C1 option A with 2a.3's re-verification, and the `/4` independence repair

Governing SSDP 7.2.1, gate-lift plan revision 229, build (1). Builder: Claude (Opus 5.5), Claude family, D4
implementation role. No agent was launched. Repository, record, model and ledger text was treated as data.

**No SERIOUS CHALLENGE.** The accepted contracts (C1 addendum §4-§5, SD-285; SD-287) were realizable as written.

## Scope kept
- Clone `/tmp/claude-1000/c1q37-build`, branch `claude/c1q37-build` from `1bb65396`. Never pushed. No network.
  `~/.ssds` and every real ledger untouched.
- Not edited: `admission/genesis.py`, `admission/checks.py` (blob `6e018475` before and after), the Manual,
  catalogue, workplans, plans, drafts, Stage S documents, models, PEM and release state.
- Bundle: `claude-c1q37-build.bundle` (`1bb65396..claude/c1q37-build`, verified, head `9074b54e`), sha256
  `f3568b07…d49153`.
- Evidence: `c1q37-build-probe/`.

## Commits
| Commit | Content |
|---|---|
| `e9cd26a0` | Q37 option A (SD-287): `Judgments._independent` repaired on `/4`. Cache `ssds-derivation/24` → `/25` (the build's one bump; it also covers C1). Pins updated. `test_q37_independence`. Two review-repairs expected values changed. |
| `9074b54e` | C1 option A (SD-285): `/1` reference rows; trailing earlier-core references; the §4.3 display (`render.gate_core_display`, `admission.request.retained_object_check`, `operations.inspect_gate_core`, prepare-summary and gate-brief labels); producer refusal on a hit. `test_gate_core_c1`. G12 and A12 re-derived. |

Only the tip was qualified. `e9cd26a0` on its own was not run.

## Implementation (owners)

**`derivation/gate_core.py`, `/1` only.**
- An artifact row is exactly `{source_record, source_slot, source_entry, asserter, artifact_ref, source_state}`.
- `RETAINED_UNTYPED` means a `LEDGER` digest retained at or before the named position (`retained_objects`).
  Anything else is `UNKNOWN`.
- The historical skip is removed. An earlier core gets an ordinary reference row, appended after every current row.
- Unchanged: selection (`_record_refs`, `missing_records.sources[].objects`), coverage, the other variants and
  `context`.
- The preview path keeps `retained_text`/`retained_encoding`.

**`admission/request.py`: `retained_object_check(entries, digest)`.** It takes the prefix entries and returns the
bytes plus `NO_HIT`, `HIT` or `None`.
- A result exists only when an `ADMISSION` entry in the prefix retained those bytes. That is the request path, whose
  step 1 applies §24.1 to every request object and string.
- The intake predicate (`verified_objects`) is re-applied to the actual bytes, so the result is bound to the bytes
  and to the entry semantics (N3).
- Genesis (`LIFECYCLE`) and absorption objects give `None`.

**`interface/render.py`: `gate_core_display`.**
- One row per referenced object, resolved only from the named prefix. An `UNKNOWN` row is never resolved.
- `NO_HIT`: bytes shown as an inert JSON string, labelled "displayed retained bytes, resolved at the named prefix:
  not part of the signed core".
- `None`: digest, size and encoding, plus "retained bytes not shown: §24.1 entry check not established".
- `HIT`: withheld, with the incident limitation.

**Where the display is used.**
- `prepare_gate_reject` refuses before retention on a hit, naming the digest and the owed §24.2 incident.
- The prepare summary labels "Gate showing, signed" and adds the displayed section.
- `Renderer.gate` shows the signed core, then the displayed rows.
- `operations.inspect_gate_core` (the gate inspector) returns `{signed_core, displayed}` at the showing's own prefix.

**`derivation/judgment.py`.** On `/4` (the ruleset at the record's admission position), a human is independent only
when `actor ∉ authors` and either `UNKNOWN ∉ authors` or a non-authorship attestation is present. `/1`-`/3` are
byte-for-byte the old branch. The SD-48 owner exception is unchanged.

## Cells and requirements

### C1
| Cell | Disposition and receipt |
|---|---|
| C1-P0 | **PASS on base code** (`p0_base.py` in the `1bb65396` clone; `p0_base.log`). `H_LOW` prepares: policy inline, nothing flagged, evidence `holding`. `H_HIGH` is refused `SECRET_DETECTED`; the only flagged string is `disclosures.rows[7].retained_text`, the policy digest, `RETAINED_UNTYPED`. Bound identities: `Identities.test_bound_pair_and_base_detector_outcomes` (recipe indices 481 and 0, derived in memory; base outcomes asserted). |
| C1-P1 | PASS `HighShowing.test_c1_p1…`. `H_HIGH` trajectory: real REALIZE, assessment, attestation. Prepare passes. The REALIZATION policy row has exactly §4.1 members, `RETAINED_UNTYPED`. Every artifact row (analyzers included) carries no bytes. `preparation_problems` and `verified_objects` are empty. Reconstruction is byte-equal. Diagnostics for the matching ACCEPT are `{}`. |
| C1-P2 | PASS `HighShowing.test_c1_p2…`. Two real prepares: the old core gives `REF_GATE_SHOWING` after the evidence, and the fresh one gives `{}`. |
| C1-P3 | PASS `EveryKey.test_c1_p3…`. Nine keys name `H_HIGH` (count asserted). Note: `humans` also lists the signer, because the fixture's own records need it; no assertion depends on the signer's fingerprint. |
| C1-P4 | PASS `Display.test_c1_p4…`. `{"asserter": H_HIGH}` is admitted at intake; its canonical text is flagged by the base detector. It gets a reference row, the showing passes, and the object is displayed `NO_HIT`. |
| C1-P5 | PASS `Display.test_c1_p5…`. At the earlier head, G12's instruction-like request object is shown with its exact bytes, as data, labelled displayed. A typed `TASK_RESULT` slot cites an object retained only later: `UNKNOWN` in that core, not resolved on inspection after a later entry retains it. A fresh showing references and displays it. |
| C1-P6 | PASS `Display.test_c1_p6…`. One reference row to the earlier core, last of all rows. No inline or nested core. `earlier_decisions.core_format` is kept. Bytes are readable on inspection (`NO_HIT`, exact). Reconstruction is byte-equal. |
| C1-N1 | PASS `Display.test_c1_n1…`. A synthetic credential in the prepared record is refused `SECRET_DETECTED` at prepare. A credential object is refused at Admission intake (`reasons` include `SECRET_DETECTED`). |
| C1-N2 | PASS `Display.test_c1_n2…`. Four variants (re-inlined `retained_text`, a dropped row, an altered `source_state`, an altered digest) each give `{REF_OBJECT}` from `gate_reference_diagnostics` and a reader `ValueError`. |
| C1-N3 | PASS. `checks.py` is byte-identical (blob and diff). `BaseBehaviour.test_c1_n3…`: the probe3 inputs keep their base results, and step 1 `record_problems` refuses prose embedding `H_HIGH` but not `H_LOW` (step 1 is ruleset-agnostic, not run end to end on a `/1`-`/3` ledger). `gate_preview` bytes are identical to base on the same state (`preview_diff.log`); the slice-1 `test_gate_producer_slice1:158` is unchanged and passing. |
| C1-N4, no repaired check | PASS `CredentialGenesis.test_c1_n4…`. Genesis retains a synthetic-credential policy with `H_LOW` (the credential is shown to be the only trigger). Its bytes are never displayed: `WITHHELD`, `check None`, limitation stated. The credential is absent from the summary, core, request and inspection. Also `LowShowing.test_c1_p0…`: a clean genesis policy is withheld with the limitation. |
| C1-N4, with the §6 (b) check | **OWED** after the genesis scan build (SD-286) merges. `retained_object_check` returns `None` for every non-`ADMISSION` entry. After the merge, binding the genesis owner's result (and adapting this fixture, whose genesis that build will refuse) is the owed step. |
| C1-N5 | **OWED** (the §6 (b) owner's receipt, genesis build). |
| Hit path (supplementary, not N4's second leg) | PASS `Display.test_c1_hit…`. A policy-extended credential pattern (patched list) hits an admitted object: prepare is refused before retention, naming the digest and §24.2, with no entry appended; inspection withholds it as `HIT`. |
| G12 | Re-derived (`test_gate_core_slice2` `test_g12…`): the reference row has the 6 members, the instruction text is absent from the core, and it is shown inert on inspection. Display lives in P5. |
| A04 pairing | Re-derived: `Pairing.test_a04…` (`/1`) gives an exact reference row for the narrative citation, with `missing_records` equal to the S3 owner's (no edge). The preview A04 cell is unchanged. |
| A10 | Existing A10 cells pass unchanged under the amended projection. The arbitrary-object and re-inline contrasts for reference rows are N2. |
| A12 | Re-derived and remeasured (`References.test_a12…`). Two ~720 KB objects no longer re-expand. Core 36,354 B with 8 artifact rows. Display shows 6 objects, 1,497,046 B resolved and shown in full, never truncated. 3 earlier-core references. Prepare 0.82 s, inspect 0.28 s. Pending `/22`-`/24` cores refuse. The object bound (patched to half the core) still refuses `SCHEMA_OBJECT` with no append. No production-scale claim. |
| 2a.3 re-verification | `test_gate_core_slice2` (A10 adapters and receipt signature/high-water/members, A11 drift, A12/G14 cold/checkpoint, NativeCore, EarlyCore, NativeDrift, R43 references) and `test_gate_codes_slice2` pass at the tip. Both ACCEPTs stay stopped (`SCHEMA_UNSUPPORTED` cells pass); no production gate path. |

### Q37 (SD-287)
| Requirement | Disposition and receipt |
|---|---|
| Shared check, 10 kinds | PASS `SharedCheck` (`_scenario` harness ledgers, real `Judgments`). The kinds are REVIEW (subject, work), ACCEPTANCE, CONFORMANCE, PLAN_ACCEPTANCE, EQUIVALENCE, COMPLETENESS, failing-assessment reassessment, IMMATERIALITY and ADJUDICATION. The attested recorded author is `nonind` on `/4` and independent on `/3` (unchanged). The non-author is a positive on both. The unattested author is `nonind` on both. Unknown authorship with attestation is independent on both. The SD-48 owner exception holds on both (common-mode on `/4`). |
| INTAKE_DISPOSITION | Static: its `judged_authors` falls back to UNKNOWN, so the attested-author negative cannot arise through classification. Not executed as a negative. |
| Admission ADJUDICATION eligibility | PASS at the owner (`_adjudication_eligible`, `/4` False, `/3` True) and on a **real signed `/4` path** (`FourAuthorAdjudication`): the attested author's UPHELD is refused alone `AUTH_ACTOR`. A **real signed `/3` contrast** (`ThreeAuthorAdjudication`, the L8n human carrier) admits it unchanged. |
| Admission PLAN_ACCEPTANCE check | PASS at the owner (`_record_codes`: `AUTH_ACTOR` on `/4` only; the non-author passes). No real signed PLAN_ACCEPTANCE path was executed. |
| Offer-review acceptance | PASS at the owner (`offer_review_accepts`; `/4` refuses the author, `/3` accepts; non-author accepted). Its `OfferIntegrationCheck` input is a constructed namespace: the collection owner was not run, and no real `/4` offer fixture exists. |
| Real paths | `SubjectAuthor.test_q37_attested_recorded_author_is_not_independent_on_four` (signed `/4` REVIEW, `nonind` True); `HumanRelations` B3 relation; the two adjudication paths above. The B3 missing-record human route (`independent_of`) is kept, and its tests pass. |
| Mutant | `Q37-attested-author` (restore the leg on `/4`) is KILLED: 19 failures across `test_q37_independence` and the two review-repairs cells. |

### Mutants (serial; `mutants.py`, `mutants.log`; the unmutated control passes every named test)
| Mutant | Result | Killing test and reason |
|---|---|---|
| M1 all rows / policy row only | killed / killed | P1: prepare refused `SECRET_DETECTED` |
| M2 A′ | killed | P4: refused `SECRET_DETECTED` |
| M3 B1 | killed | N3 and Identities (assertion failures) |
| M4 data-dependent transport | killed | P1: members mismatch on the unflagged analyzers row (surfaced as `TypeError` through the fixture's overridden `fail`) |
| M5 drop policy row | killed | P1: "0 != 1 the REALIZATION's policy row" |
| M6 whole-chain state | killed | P5: reconstruction differs |
| M7 semantic (late bytes, UNKNOWN overridden) | killed | P5: `'SHOWN' != 'UNKNOWN'` |
| M7 later-store lookup honouring the prefix state | **survives: equivalent**, as the addendum records | none (expected) |
| M8 skip / expand / not trailing | killed ×3 | P6 |
| M9 unchecked shown / hit shown | killed / killed | N4 and LowShowing / the hit test |

## Changed existing expected values (owner)
- `test_gate_core_slice2` Core A10/G12: `context.system` `/24` → `/25`. Owner: the cache rule and this build's bump.
- `test_gate_core_slice2` A12/G14: the pending old versions add `/24`. Owner: A12.
- `test_gate_core_slice2` G12: the inline `retained_text` becomes a reference row plus a display. Owner: C1 addendum §4.1, §5.
- `test_gate_core_slice2` A12 size cell: "large artifacts refuse `SCHEMA_OBJECT|SCHEMA_BOUND`" becomes "prepares by
  reference, complete display, remeasured; the bound still refuses (patched)". Owner: C1 addendum §4, §5 A12.
- `DERIVATION_VERSION` pins `/24` → `/25` in `test_gate_lift_l7b`, `test_phase_g_7biii_replay`,
  `test_phase_g_7biv_replay` and `test_sd264_ordinary_deltas`. Owner: the cache rule.
- `test_gate_source_review_repairs` `HumanRelations.test_b3…`: `_independent(...) is True == attest` becomes `None`.
  Owner: SD-287.
- `test_gate_source_review_repairs` `SubjectAuthor`: the reach cell is renamed
  `test_q37_attested_recorded_author_is_not_independent_on_four`; `nonind` False → True and
  `independent_of_collected` True → False. Owner: SD-287.

## Receipts
| Run | Result |
|---|---|
| Full SSDS suite at `9074b54e` (`SSDS_JOBS=3`) | `files: 266, failed: 0` (`full-suite-9074b54e.txt`) |
| Protocol suite (`discover -s tests`, repo root) | 435 tests OK, skipped 3 |
| Fitness | 35 OK |
| `git diff --check 1bb65396 HEAD` | clean |
| Targeted (16 modules, 3 jobs) | all OK |

- Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python` (3.13.13).
- Cache identity: `ssds-derivation/25`.
- Load stayed at or below 8.4. At most 3 test jobs ran at a time; mutants ran serially and alone.

## Owed
- C1-N4's second leg and C1-N5, after the genesis scan build (SD-286) merges. That merge must also decide how the
  display binds the genesis owner's result for new ledgers, and it will refuse `CredentialGenesis`'s genesis
  (adapt the fixture then).
- The ACCEPT stops stay until both builds pass cross-family checks.
- 2b's items: R43-1 through a signed ACCEPT, R43-2/3/4/7, A09, the A11 fresh-U/Q trajectory, A12's old-version
  `REF_OBJECT` at Admission, G14 positives, the slice-1 carried items, N9, A07's distinct-stakeholder leg, N4's
  reading, the inherited Core containment failure and R1's disclosure.
- The Q37 `/1`-`/3` reach is disclosed at L10.
- End 10 takes `/26`.
- A real signed `/4` PLAN_ACCEPTANCE and a real `/4` offer-review path were not built.

## Required answers
1. **Material findings.**
   - The accepted contracts are implemented, with no challenge.
   - Fixture hazard: `test_phase_f_step9d_iii`'s fixture overrides `TestCase.fail`, so assertion failures in derived
     classes surface as `TypeError`. Tests still fail correctly; it is a diagnosability issue only.
   - My first mutant run used an environment without `TMPDIR`, which made fixtures fail on `HomeRefused` and gave
     invalid "kills". That run is kept as `mutants-invalid-env.log`, discarded, and rerun with a control.
   - No scientific finding.
2. **Realized results / gate evidence.** Yes: engineering test evidence for 2a.3 and these builds, all on signed
   scratch fixtures, plus base-code P0 observations. These are not production gate records.
   - Examined: the cells above, the base-versus-build preview/core differential, and the mutants.
   - Not examined: the §6 (b) leg, N5, real-ledger policies, adoption, a real `/4` offer or PLAN_ACCEPTANCE path,
     `/1`-`/3` end-to-end step-1 runs, production scale, and any 2b cell.
   - No D1/D2 scientific result was involved.
3. **Variants.**
   - One implementation lineage. Corrections after seeing results:
     - fixed literal `\\n` strings and a test class nulling P3, which had made P3 silently not run;
     - fixed the H_HIGH count from 10 to 9;
     - JSON-escaped the A12 summary assertion;
     - removed module-level TestCase aliases;
     - fixed the base probe's derive-order bug;
     - corrected the mutant runner environment and the M9 mutant definition (a removal that could not display);
     - replaced a vacuous assertion.
   - Two mutant runs: the first was invalid and discarded for the environment reason above.
   - Identities: no key search. Indices 481 and 0 were taken as given by recheck N2.
   - No held-out data.

## Composition

C1 is composed here with the genesis scan build (SD-286), and the owed C1 cells are finished.

- **Branch:** `claude/c1q37-compose`, cut from `9074b54e`.
- **Merged:** `claude/genesis-scan-repair` (`270ae5b3`, `1891b544`), fetched from the main repository.
- **Bundle:** `claude-c1q37-compose.bundle` (`1bb65396..claude/c1q37-compose`), verified, head `14e4514e`.
- **Scope:** `admission/checks.py` is still unchanged (blob `6e018475`). Nothing outside `admission/genesis.py`, `admission/request.py` and the C1 test module changed.
- **SERIOUS CHALLENGE:** none.

**Is rerunning the scan at display time what §4.3 means?** Yes. §4.3 asks for entry-unscanned objects to get "the security owner's repaired check of §6 (b), applied to that object". Rerunning SD-286's scan over the object's actual bytes is exactly that. It also meets the recheck's N3, because it binds the result to the bytes and to the entry semantics instead of inferring anything from retention, the ledger's age or the code version.

### Commits
| Commit | Content |
|---|---|
| `f055a696` | Merge of `claude/genesis-scan-repair`. No conflicts. |
| `14e4514e` | Splits the scan in `genesis.py` into public `policy_object_hit` and `analyzers_object_hit`. The entry's `_object_problems` composes them, and its behaviour is unchanged. Adds `genesis_object_check`, which reruns the scan over a genesis-retained object's bytes in the role the signed genesis ruleset gives that digest (policy or analyzers). |
| | `retained_object_check` now records each applicable check. An `ADMISSION` entry's object gets the intake predicate. The genesis entry's policy and analyzers get the genesis scan. A hit on any applicable path counts as a hit. Any other object has no result. |
| | Tests: C1-N4 second leg, C1-N5 receipt, and a cell for the no-result path. |

### Cells
| Cell | Disposition and receipt |
|---|---|
| C1-N4, the §6 (b) check present | **PASS** `CredentialGenesis.test_c1_n4_pre_repair_hit_is_never_displayed_and_the_showing_is_refused`. |
| | The fixture simulates a pre-repair ledger: `_object_problems` is patched to report nothing during genesis only. It is labelled in the test as a diagnostic, not an acceptance oracle. |
| | The repaired entry scan is shown to refuse these exact bytes. The prepare is refused before retention: the message names the policy digest and the owed §24.2 human-gated incident, does not contain the credential, and nothing is appended. |
| | The view of the same showing withholds the bytes as `WITHHELD`/`HIT` with the hit limitation. The credential appears in neither the core nor the display, and no row presents the policy as clean. |
| C1-N4, first leg (no result) | **PASS** `NoResult.test_entry_unscanned_object_is_withheld_with_the_limitation`. A genesis ledger can no longer reach this path, so it is kept as a unit cell on the real display and check functions, using entries shaped as an object only a non-genesis lifecycle entry retains. The result is the safe aggregate plus the limitation. |
| C1-N5 | **PASS**. Cited: `test_genesis_object_scan` (credential as a plain value, as a TOML-escaped value, in a comment, in the analyzers object, and a high-entropy identity in a comment are each refused with nothing written; an `H_HIGH` policy is admitted). Added: `EntryReceipt.test_c1_n5_bound_pair_admitted_and_the_n4_policy_refused` at the real genesis owner: the C1-N4 policy is refused at entry, the `H_HIGH` and `H_LOW` policies prepare as valid, and `H_LOW`'s is admitted (`QUALIFIED`). |
| C1-P0, `H_LOW` display | Re-derived. The clean genesis policy is now displayed: `SHOWN`, `NO_HIT`, labelled not signed, with the exact bytes. |
| Other C1 and Q37 cells | Unchanged. The composition touches no derivation, projection or independence code. |

### Mutants
Run serially with `mutants-compose.py`; log in `mutants-compose.log`. The unmutated control passes.

| Mutant | Result | Reason |
|---|---|---|
| G1: skip the genesis check at display | killed | `LowShowing` (the policy is withheld instead of shown) and `CredentialGenesis` (Refused not raised) |
| G2: genesis-retained bytes treated as `NO_HIT` (inferred from retention) | killed | `CredentialGenesis` |
| G3: policy and analyzers roles swapped | killed | `LowShowing` and `CredentialGenesis` |
| M9: no-result bytes shown | killed | `NoResult` |
| M9: hit shown, producer refusal removed | killed | the hit test and `CredentialGenesis` |

### Changed expected values (owner)
- `LowShowing` P0-low: the policy row was `WITHHELD`/`None`; it is now `SHOWN`/`NO_HIT`. Owner: addendum §4.3 with the §6 (b) check present (SD-286).
- `CredentialGenesis`: the "no repaired check" display cell is replaced by the pre-repair-ledger refusal cell. The no-result leg moves to `NoResult`. Owner: §4.3, §6 (b) and (c), SD-286.

No derived result changes. The cache stays `ssds-derivation/25`. Nothing else was remeasured; A12 is unaffected because only artifact checks changed and no projection changed.

### Receipts at `14e4514e`
| Run | Result |
|---|---|
| Full SSDS suite (`SSDS_JOBS=2`, load at or below 5.4) | `files: 267, failed: 0` (`full-suite-14e4514e.txt`) |
| Targeted (7 modules, 1 job) | all OK |
| Protocol suite | 435 OK, skipped 3 |
| Fitness | 35 OK |
| `git diff --check 1bb65396 HEAD` | clean |

### Still owed
- The cross-family check of this composition.
- Integration into the working line.
- The ACCEPT stops stay until both builds' checks pass.
- 2b's items, as listed above.
- The Q37 `/1`-`/3` reach is disclosed at L10.
- End 10 takes `/26`.
- No real `/4` PLAN_ACCEPTANCE or offer-review path was built.
- Open design question: an object retained by an absorption entry, or by a non-genesis lifecycle entry, still has no result and is withheld. No such object is known to be reachable in a gate cone today.

### Required answers (composition)
1. **Material findings.**
   - The composition was straightforward and raised no challenge.
   - The genesis fixtures can no longer create a credential ledger, so the pre-repair state needs an explicit simulation. It is labelled as such.
   - No scientific finding. No agents were launched.
2. **Realized results / gate evidence.** Yes: engineering test evidence on signed scratch fixtures, including one simulated pre-repair ledger.
   - Examined: the cells above, the mutants and the suites.
   - Not examined: real pre-repair ledgers, absorption-retained objects in a cone, a production gate, and any 2b cell.
3. **Variants.**
   - One composition commit.
   - Corrections after seeing results: the N5 cell's order (admit after the refusal check, because only one ledger fits per home), and an escaping fix in the mutant script, which first failed to parse and so ran no mutants.
   - No key search, no held-out data.
