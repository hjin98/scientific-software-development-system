<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra cross-family review of 14e4514e (PASS); source scratch-l9-2026-11-20/7b0-slice2/CODEX-C1Q37-REVIEW.md. -->
# PASS — bounded review of C1/Q37 composed with the genesis scan

**SERIOUS CHALLENGE: none newly raised. Blockers: none found in the reviewed build.** The narrowed historical
SC-7B0S2-C1 is the accepted basis for SD-285's representation change, not a challenge this review silently erases.
The composed candidate conforms to SD-285, SD-286 and SD-287 within the examined scope. This is review evidence
for build (1) composed with build (2), **not** stakeholder acceptance, integration, permission to lift an ACCEPT
stop, slice-2b qualification, end-10 completion, installation or production authorization.

Reviewer: Codex, GPT-family AI reviewer, 2026-12-03. Requested configuration: **gpt-6-astra**; the exact serving
subtype is not independently attested by this record. One reviewer; no delegated agents. This context authored
none of the candidate. It is cross-family relative to Claude's C1/Q37/composition and scan repairs, but **same
model family as Codex Sol's original genesis scan**. Claude's earlier review of that scan is separate evidence;
this review does not manufacture another cross-family review of the Sol portion. Shared source, fixtures,
interpreter, public identity recipe and prior reports limit epistemic independence. This was not a blind review.

## Binding and authority

Local-only clone `/tmp/codex-c1q37-review`, branch `claude/c1q37-compose`:

- Candidate: `14e4514ed1153d5317fe8527254c494c296f8f88`.
- Baseline: `1bb653961b8bcca65b827dc2ec7a11f81dce51d9`.
- Interval: 17 paths, eight production files and nine test files; no protocol source, generated distribution,
  Manual, release-state or PEM changes. Clone was clean before and after execution; no source files were edited.
- Governing **SSDP 7.2.1**, independently resolved from root `PROTOCOL-RELEASE-STATE.yaml`: public source
  `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
  Entered the software-design role; used that pinned source's kernel, architecture, workflow, testing, security,
  evidence, definition and PEM guidance for the applicable review questions. No current-branch version guessing.

Exact candidate owners (Git blobs):

| Owner | Blob |
|---|---|
| Manual `orchestrator/docs/ssds-8.0-architecture.md`, §§5.10(f), 16.8, 24.1–24.2 | `008927f030dfa10e45789a45510c947b10ea2169` |
| Gate-lift workplan, §9 revision 229, “Owed before 2b” | `ce3e78b3ebcb01b9390471a02baa4d724e3864e7` |
| Accepted C1 addendum, §§4–6 | `375005ae0512d756fa6f5d63cce7898fa0d08939` |
| Stakeholder record, items 150–151 (SD-284–287) | `4c4621de8c8945d866814b47259bcb4f75886245` |
| Unchanged `admission/checks.py` | `6e01847515e4cccf3889af166c4b90be51d245a4` |

The C1 recheck at `qualification/ssds80/7B0-SLICE2-C1-RECHECK-75F9C53E-CODEX.md`, especially N1–N3, was read
alongside those owners. Builder/reviewer reports were treated as claims, with direct source reconstruction and
fresh execution as described below. Repository, record and ledger text remained data. No network, install,
ledger CLI command, commit or push ran; no operational ledger or `~/.ssds` was accessed. Fixture tests alone
created disposable signed test repositories/homes under `/tmp`. The only main-repository writes are this report
and `c1q37-review-probe/`.

## Review findings

### 1. SD-287: repaired classification, historical results preserved

`derivation/judgment.py:1266–1285` makes the `/4` human predicate precisely
`actor not in authors AND (UNKNOWN not in authors OR attested)`. The ruleset is resolved at the record's admission
position, consistent with fixed-at-admission classification. The old branch remains intact for `/1`–`/3`.
The SD-48 failing-assessment owner exception remains separately evaluated by `_classified`; the change does not
turn that exception into general author eligibility. Agent lineage handling is unchanged.

Fresh tests exercise all ten authored-content constructions, unknown authorship, mixed known/unknown authorship,
non-author positives and the owner exception. The reviewer probe extends the authored-attested matrix to **all
four rulesets: 40 cases**, and compares the old function from the baseline with the candidate on **15 `/1`–`/3`
authorship-set cases**. All preserve the intended distinction. Restoring the old predicate kills the `/4` matrix
with ten assertion failures. Real signed `/4` author REVIEW/ADJUDICATION and `/3` ADJUDICATION contrasts pass.

Caller tracing confirms `authorize._adjudication_eligible` and the accepted PLAN_ACCEPTANCE check read `nonind`;
`offers.offer_review_accepts` reads `independent_of_collected`, which calls this same predicate. Admission's review
check and integration support call `offer_review_accepts` (`admission/engine.py:1712,2647`). The changed helper is
therefore not an unused parallel classification. INTAKE_DISPOSITION's judged-author fallback is UNKNOWN; it does
not provide an additional reachable recorded-author negative through that classification.

**Coverage limit:** PLAN_ACCEPTANCE's changed refusal was tested at `_record_codes`, and offer acceptance at
`offer_review_accepts` with a constructed collection result, plus source tracing of the callers. Neither this
review nor the build supplies a new signed `/4` PLAN_ACCEPTANCE or a full `/4` collection-to-offer-review
trajectory. These results establish the changed classification and its consumers, not independent qualification
of the unchanged collection/authorship machinery or every signed pipeline. The signed REVIEW/ADJUDICATION
trajectories provide assembled integration evidence for the shared classification. No production offer-path
qualification is claimed.

`derivation/history.py:91` is the single `DERIVATION_VERSION` definition, advanced `/24` → `/25` for the combined
projection/classification change. The genesis composition adds no derivation change and appropriately consumes
no second number. Cache rejection/cold-warm reconstruction tests pass; end 10 remains a later bump/work item.

### 2. SD-285: reference transport and its real display boundary

`derivation/gate_core.py:150–198` removes bytes only from `/1` artifact rows, preserves their six specified
members and prefix-bound source state, and appends historical-core reference rows after current rows. Required
typed rows are not replaced by digests. Preview retains its former inline representation. The fresh baseline
comparison finds identical preview bytes, non-artifact rows, non-disclosure core members and coverage; the extra
artifact reference is the earlier core that the old projection skipped. This comparison uses one common derived
state and baseline module, not independently generated expected output.

`interface/operations.py:338–366` reconstructs and verifies the receipt before resolving display at the named
prefix. `interface/render.py:149–194` shows checked bytes separately from the signed core, leaves late-only rows
UNKNOWN, and withholds absent-result/hit bytes. `cli.py` labels the prepare summary's signed and displayed portions.
The producer's hit check (`operations.py:80–83`) runs before retaining the showing and reports the digest and
owed §24.2 incident, without echoing the credential. New request records/objects still pass the unchanged detector.
The display's `NO_HIT` is a bounded predicate result, not confidentiality clearance; §16.8/§24.2 still govern
content known sensitive by other means. This review neither verifies nor authorizes incident remediation.

Fresh C1 and reader tests cover P1–P6, N1–N5's composed paths, exact reconstruction, tampered reference rows,
receipt signature/high-water/member checks, G12 inert content, A04 pairing, A10 adapters and A12 cache/size effects.
The base-code P0 discriminator is **reused evidence**, not a new baseline ledger run: inspected `p0_base.py` and
`p0_base.log` report H_low preparing inline and H_high refused solely at the policy's retained-text row. Both
public identities and their base detector outcomes are freshly checked by the candidate tests. The preview
comparison script was inspected and rerun; its lineage remains builder-authored.

Fresh A12 measurement: **36,354-byte core; 8 artifact rows; 6 displayed objects; 1,497,046 bytes resolved and
displayed; 3 earlier-core references; prepare 0.803 s, inspection 0.284 s**. The large objects are asserted equal
in full, including the summary, and the patched object bound still refuses without append. These are single-run
fixture observations, not production limits, timing guarantees or independent scale samples. The byte count is
valid for these ASCII fixture objects; the test's general `len(str)` display metric is not a UTF-8 byte counter
for arbitrary non-ASCII content.

### 3. SD-286: four scan legs and refusal before Git writes

`admission/genesis.py:132–158` combines raw credential patterns, the full existing detector over decoded TOML,
non-value/comment entropy without value exemptions, decoded-key entropy without value exemptions, and parsed
analyzer JSON. The decoded-key leg closes Claude review N1's escaped-key hole. String masking follows already
validated TOML; comments containing quote characters do not start strings. The entropy threshold remains 4.5
bits/character with tokens at least 20 characters; no detector-function change or arbitrary identity search occurs.

Preparation calls the scan after successful policy parsing and before publishing the proposal/object workspace;
admission rechecks the digest-bound, validly signed actual object bytes at `genesis.py:549`, before repository
creation/import/append. Fresh tests assert refusal with no ledger repository, witness/high-water publication or
product refs/object/status mutation, including a changed and re-signed workspace. Clean high-identity policy bytes
are admitted unchanged. Both H_low and H_high positives and the credential negative are exercised across the
composed N5/genesis tests.

The reviewer additionally exercised plain, fully escaped and partly escaped quoted keys in three placements,
their clean identity-value counterparts, and a quote-bearing comment. Removing decoded-key scanning and disabling
comment skipping are each assertion-killed by the repaired committed test. This independently verifies that
Claude's N1/N3 repairs are substantive and discriminated, rather than relying on the earlier review's PASS.

**N2 remains a disclosed nonblocking limitation.** `schema = 1\npublication.takeover_wait_seconds=1234.5678\n`
is refused; inserting spaces around `=` gives the same parsed policy and passes. The reviewer reproduced both.
The token pattern joins syntax/non-value characters into a high-entropy token. This is fail-closed, has a concrete
human repair, and the accepted contract does not mandate a narrower token grammar. It is acceptable for this
bounded repair; it is not evidence of zero false refusals. No scanner redesign was performed.

### 4. Composition and challenge pass

Rerunning the genesis scan is consistent with addendum §4.3/§6(b) and recheck N3: `genesis_object_check` selects
policy versus analyzers using the signed genesis ruleset's digest role, then applies that owner's check to the
actual retained bytes. It does not infer an old scan result from ledger age, code version, retention or format.
Unparseable bytes produce no result. Authenticated chain reading supplies digest integrity; the helper's contract
does not itself authenticate arbitrary caller-created entries.

`retained_object_check` (`admission/request.py:247–279`) correctly merges **HIT > NO_HIT > None**. None is absence
of an applicable established result, not an adverse result. A successful applicable check on the same
integrity-bound bytes is sufficient even if another retention entry supplies no check. A hit under any applicable
role must still dominate. The reviewer checked both entry orders and earlier/later prefixes. A diagnostic
polyglot—canonical JSON `[H_high]`, also valid TOML with a quoted table key—gives request NO_HIT but policy HIT.
The composed result is HIT in either order. Thus format, digest or one clean interpretation cannot launder an
actual hit from another retaining role. This is a helper-boundary diagnostic, not a fabricated claim that a live
dual-role genesis was admitted.

The simulated pre-repair ledger in `CredentialGenesis` is honest: the genesis scan is disabled **only during
fixture setup**, explicitly labelled diagnostic; actual prepare/display uses the repaired owners. A separate
unpatched entry test establishes refusal of those bytes. It does not claim that current genesis admits a secret
or that a real historical ledger was replayed. Absorption-only/non-genesis-lifecycle-only objects correctly remain
None/withheld absent a separately established check. The review's mixed-retention probes test that limitation,
not whether such an object is currently reachable from every gate cone. Withholding remains a visible adequacy
limit, never a basis for asserting a complete later positive gate.

Out-of-matrix attempts covered same bytes under different roles, checked-plus-unchecked retention, order reversal,
late-only retention, attested recorded authors under all rulesets, and representation-preserving TOML edits. No
counterexample to the accepted composed boundary survived. No new inadequacy of SD-285–287 was established.

### 5. Changed expected values and S-43 relabel

Each changed existing expectation has an independent owner:

| Change | Owner and disposition |
|---|---|
| `/24` → `/25` pins; `/24` becomes retired for pending cores/checkpoints | SD-287 cache bump, C1 §4.6/A12; correct |
| G12 inline text → six-member reference plus separately inspected exact text | C1 §§4.1/4.3 and P5; correct |
| Large A12 artifacts now prepare by reference; full display measured; core bound still refuses | C1 §5 A12; correct, not a weakened size test |
| HumanRelations author predicate becomes None; SubjectAuthor becomes nonind and not independently collected | SD-287; correct |
| Clean genesis policy changes withheld/None → shown/NO_HIT | C1 §4.3 after SD-286's actual check; correct |
| Old credential-genesis cell becomes a pre-repair diagnostic; no-result cell moves to lifecycle-shaped input | C1 N4/N5 and §6; correct with the stated diagnostic limit |

S-43 ancestor `2461c21426a5d2400ca06e091def35b2fd362835` changes only its three specified files: comments and
`('proposed',) + wrong` → `('settled',) + wrong`. SD-284 accepts the checked revision-16 semantics and vocabulary;
“settled” now accurately labels the reference reading. The model branches on named wrong readings, so that key
change does not change the reference function's semantics. Fresh direct evaluation: **82 settled expectations
and 53 named wrong-reading discriminators pass**. This remains a finite design model, not Admission qualification.

## Execution and evidence limits

All fresh Python work used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`, with `PYTHONPATH=src` (plus `.`
for the inspected preview script), from clone `orchestrator/`, and `TMPDIR=/tmp`. Suite commands unset `CI`,
`SSDP_VALIDATE_PUBLIC_FALLBACK` and `SSDS_LIVE_SANDBOX`. `/proc/loadavg` was read before jobs; observed one-minute
values were 1.79–4.99, below 16. At most two test processes ran simultaneously. Three mutants ran serially in one
clone process, with no full suite running; patch contexts restored originals and no source file changed.

Receipts are in `c1q37-review-probe/`:

`bindings.json` binds the candidate, changed source/test bytes, this report, fresh probe/log artifacts and the
named reused builder receipts by SHA-256. Those hashes preserve identity, not the truth of a receipt's claims.

| Fresh execution | Result |
|---|---|
| `-m unittest -v` modules `test_gate_core_c1`, `test_q37_independence`, `test_genesis_object_scan`, `test_admission_genesis`, `test_fitness` (all under `tests.ssds`) | **102 tests OK**, 73.415 s; `focused.log` |
| Modules `test_gate_core_slice2`, `test_gate_codes_slice2`, `test_gate_source_review_repairs`, `test_gate_producer_slice1` | **69 tests OK**, 256.433 s; `readers-regression.log` |
| Inspected builder `c1q37-build-probe/preview_diff.py`, using extracted exact baseline `gate_core.py` | **1 test OK**, 2.319 s; `preview-differential.log` |
| Reviewer `probe.py` | 40 classifications, 15 old-function comparisons, 12 key/value cases, comment case, N2 pair, 16 composition checks, 82 S-43 expectations/53 wrong readings; `probe.log` |
| Reviewer `mutants.py` | Two unmutated control tests pass; three mutants assertion-killed, no test errors; `mutants.log` |
| Accepted/base PEM validator, scope/blob checks, unchanged detector comparison, `git diff --check 1bb65396 HEAD`, final clone status | Schema 1 valid, five families/no notices; no diff/whitespace errors; clean clone |

**172 fresh suite/comparison tests pass**, excluding repeated mutation controls and individual probe assertions.
These counts are not independent evidence samples. The two suites execute some related fixture lineages.

Inspected but **not rerun**: builder `full-suite-14e4514e.txt` (267 modules, failed 0), protocol receipt (435 tests,
3 network skips), composition mutants, baseline P0, and the original scan build/review reports. The full-suite
receipt is a module-level builder observation, not a reviewer-observed per-test/skip inventory or self-authenticating
candidate attestation. No full-suite, root protocol suite, package build, install or Core suite ran this round.
Source/generated/Core snapshots are outside the delta. Some builder mutant summaries report test errors as well
as failures; this review does not count those summaries as assertion-only kills. Its three fresh kills are
assertion failures with passing controls.

Unexamined/unqualified: operational ledgers or credentials; actual incident halting/rotation/purge/remediation;
adoption/migration writers; production scale; a fresh full baseline P0 ledger run; the complete signed `/4`
PLAN_ACCEPTANCE/offer collection pipelines; exhaustive bitwise compatibility of every `/1`–`/3` observable;
all 2b positive ACCEPT/support/discharge/salvage and later cells; end 10; integration and installation. The named
2b obligations in the build report remain owed, including R43 signed paths, A09/A11 trajectories, A12 Admission
old-version refusal, G14 positives, N9, A07's distinct-stakeholder leg, N4, the inherited Core containment issue and
R1 disclosure. This bounded PASS closes none of those by implication.

## Historical applicability

PEM activated because C1 is memory-bound and identifies recurrence. Independently checked original repository
`main` and clone `origin/main` at `af02a1ac6236e51e99fec3b981f88c0fa3317699`, accepted by SD-144. Extracted
PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` validates freshly as schema 1, five families, no notices.
Read canonical family metadata and matched the relevant DS-001 detail. Candidate blob
`1561797125622f355f84eb27319f87e8fa4227d9` is inherited foreign memory, not a validated same-branch accepted
overlay; it was not substituted for integrated/base memory. SSDS coverage remains UNINITIALIZED and proves no
absence of recurrence. The bounded fallback is the C1 addendum/recheck and supplied build/scan-review lineage.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-evidence lesson; current testing owner independently requires real-owner claim bounds.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol profile or frozen resource replacement; runtime ruleset compatibility checked directly.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No protocol router or package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No public fallback or recovery publication.
```

No memory was updated or promoted. The DS-001 concern is addressed here by source reconstruction, real signed
fixture execution and explicit diagnostic/helper limits; its external binding is not silently relabelled accepted.

## Required answers

1. **Material findings:** no blocker or new Serious Challenge in this bounded build. Material limits are the
   retained N2 false refusal, the signed PLAN_ACCEPTANCE/offer-pipeline coverage limits, safe withholding without
   a check result, and the distinction between no-hit and confidentiality clearance. The A12 count is an ASCII
   fixture measurement, not a general UTF-8 counter or scale bound. No scientific finding arose. No agents were
   launched; tool results are included above. This is not a whole-project absence claim.
2. **Realized results/gate evidence and null envelope:** yes—synthetic engineering fixture results were run and
   earlier receipts reviewed to prepare this decision record, not a production SSDS gate record. Examined: exact
   candidate/owner bindings, classification/callers, reference projection and receipt/display, genesis entry and
   recheck, changed oracles, compatibility contrasts, S-43, limited historical applicability and three mutants.
   Materiality means truthful gate evidence, independent judgments, preserved historical semantics and preventing
   scanned hits from retention/display. Materially unexamined areas are enumerated above. No physical dataset,
   numerical method, scientific inference or D1/D2 scientific authority was relied upon; no D1/D2 tension-search
   or scientific null-result claim is made. No product retention/projection change was authored by this review.
3. **Variants/count/kind/selection/data/lineage:** one assembled production candidate reviewed, compared with its
   baseline functions/projection. Three deliberately broken in-process variants were evaluated and discarded:
   remove decoded-key scan, disable comment skipping, restore old independence predicate. Thus **four whole
   candidate/mutant configurations in this review**, with baseline-function contrasts separately disclosed rather
   than counted as a full baseline run. One reviewer probe-script version and one mutant-script version executed;
   no repairs after results, no discarded probe run. Selection was exploratory falsification of known semantic
   distinctions/repair gaps, not optimization or held-out confirmation. Data were synthetic credential-shaped
   values, deterministic public H_low/H_high identities, TOML representations and disposable fixture histories.
   No new key search; the inherited indices 481/0 and builder fixture lineage are reused. The prior C1 search of
   482 identities, reported distribution sample, original builder mutants and Claude's earlier scan mutants are
   history, **not** fresh independent trials here. Existing cases were reused for controls/mutants; no held-out
   partition exists. Beyond the inspected records, earlier project-wide selection history is unknown with no
   finite upper bound claimed. Counts above cover this bounded review only.

Revisit this verdict if the candidate, governing semantics, entry-role/check binding, relevant evidence or accepted
memory basis changes materially, or a concrete counterexample defeats a protected claim. It supplies no permission
for integration, gate-stop removal, ledger operations or deployment.
