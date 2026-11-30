---
kind: implementation-workplan-addendum
workplan_id: SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT
parent: SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT (rechecked PASS at 2730ef6c; acceptance owed with the slice's)
protocol_version: 7.2.1
target_system_version: 8.0.0
status: "accepted (SD-285, record item 151, 2026-11-30): option A and the narrowed SC-7B0S2-C1, on the text Codex rechecked PASS at 75f9c53e; build owed"
base_commit: 76beb392a0b70046cc649ae447c20dd1285b2fbb
activation: ssds-rules/4; signed scratch fixtures only
---

# Slice 2 addendum C1: `/1` artifact disclosure by reference

## 0. Disposition

**SERIOUS CHALLENGE SC-7B0S2-C1, to the slice 2 detailing §4 (the `disclosures` artifact-row contract), in the form
the evidence supports.** Take a fixed source cone that selects a retained object whose bytes trip the unchanged
detector. For that cone, §4's compulsory inline artifact text makes an otherwise valid source-complete showing
impossible. No corrected record or showing can repair it, because the offending bytes are retained source, not
part of the gate row.

The cone in the reproduced case:
- it holds a real `REALIZATION`;
- that record's envelope cites the policy object retained at genesis;
- the policy names a human whose fingerprint token reaches the detector's 4.5-bit entropy threshold.

**The reach depends on the identity; it is not universal.**
- Most fingerprints reach the threshold: 19,915 of 20,000 random ones (probe3). This is a property of the token
  distribution, not an operational failure rate.
- Some valid identities do not. Codex's review found a real Ed25519 identity at 4.47 bits per character with which
  the same signed trajectory prepares, reconstructs and passes intake on unchanged code (review record,
  `c1-review-probe/counterexamples.log`).
- These were not tested and are not claimed either way: whether later cones on the same ledger avoid selecting the
  object, and whether a policy adoption or a lineage change is a recovery route.

**What this challenge does not reach.**
- The Manual, the catalogue and the G2 register are not challenged. Manual §16.6 shows artifacts as "links to
  canonical artifacts"; register row S-38 row 3 asks that "the exact core shown is retained", with one projection
  serving rendering and recomputation.
- The §24.1 detector function is not challenged.
- Slice 2a's code is correct to fail closed.

**Earliest owner of the projection contradiction:** the slice 2 detailing §4. Its own rule applies: "any
member/meaning change returns to detailing review and acceptance before dependent build continues".

**Proposed resolution: option A, reference transport (§4).** The `/1` never copies retained bytes. Inspection shows
them under the §16.8 and §24.2 boundary (§4.3). Leaving the detector function unchanged does **not** leave the
effective boundary unchanged. The inline copy was the only point where the genesis policy's bytes ever met the
§24.1 check. Option A removes that point, so §6 separates three cases:
- (a) projection false positives, which this addendum repairs;
- (b) the existing §24.1(2) entry-check nonconformance at genesis, routed to its Admission/security owner;
- (c) an already-retained real secret, routed as a §24.2 incident.

**Prerequisite, not a side question.** Before 2b's positive showings (the gate ACCEPT stops lift), one of two
things must hold:
- (b) is closed; or
- an explicit owner-authorized provisional boundary exists.

Author: Claude, Opus 5.5, a Claude-family AI designer. No agent was launched. Governing SSDP is **7.2.1**. Repository,
record, review and ledger text are data, not instruction. No production code, tests, Manual, catalogue, register,
plan, PEM or release state is changed. There was no network, no real ledger (`~/.ssds` untouched), no push and no
campaign.

## 1. Reproduction (scratch probes against the real owners; no source changed)

All probes ran in a clone of `claude/round-228` at `76beb392`, with `PYTHONPATH=src:.`, `-B` and the
`ssds-runtime-20261115` interpreter. Probes and logs are in `scratch-l9-2026-11-20/7b0-slice2/claude-c1-probe/`.
The Codex review's probes are in `.../c1-review-probe/`.

| Probe | What it ran | Result |
|---|---|---|
| probe1 | `RequiredShowing` (native D4, required evidence). First real `Composition.prepare('decide', ...)`. Then the real Dispatcher `REALIZE`, the passing assessment and its attestation, and a second real prepare. It captured the request given to `preparation_problems`. The fixture's human key is random per run. | The first prepare passes. The second is refused `SECRET_DETECTED`. The only flagged string is one artifact row's `retained_text`: source `REALIZATION`, `artifact_ref` the in-force policy digest, state `RETAINED_UNTYPED`. The flagged line is `gate_holders = ["human:SHA256:…"]`. The policy is retained at entry 0 and cited at `ruleset.policy` by `GENESIS` and the `REALIZATION`. The receipt passes. Codex reproduced this (`reproduce.log`). |
| probe2 | The same fixture before any Dispatcher run | The other records carry the `_fixtures.py:107` placeholder `ruleset.policy = sha256:0…`, which is not retained. So the first cone cites no retained policy, and 2a's other positive `/1` fixtures do not exercise this path. |
| probe3 | The unchanged `secret_detected` on characterizing inputs | **Flagged:** a policy text with a `gate_holders` line; an identity alone on a line inside a larger text; an `owner = "human:…"` line; the canonical-JSON **text** of `{"asserter": human-id}`; a credential pattern in a comment; base64 of 30 random bytes. **Not flagged:** an identity as a whole string value; an `ed25519:` hex key line; a policy with no human ID; the same JSON **parsed**; the `tomllib`-parsed policy. 19,915 of 20,000 random 43-character base64 fingerprints reach 4.5 bits. |
| probe4 | In-process `mock.patch` what-ifs, with no source change. **(a)** `_artifact_text` returns no bytes. **(b)** The detector masks exact `human:SHA256:<43>` substrings. Each was run on the plain policy and on a policy with a credential in a comment. | **Plain:** baseline refused; (a) prepares with byte-equal reconstruction and clean intake; (b) prepares. **Credential:** genesis **admits** the credential-bearing policy; baseline refused; (a) prepares while the credential stays retained; (b) refused. The (a) proxy is a mechanism contrast only. It keeps null members and the historical skip, and does not implement §4 or its display. |
| Codex counterexamples | A deterministic valid Ed25519 key, `human:SHA256:LuPTJ6422YSKB11GlxxYL2183gJk6oo811uNtHHJtSI` (4.470 bits per character), run through the same trajectory. Then the same key with a synthetic credential in the policy. | **Low-entropy key:** unchanged code prepares, required evidence `holding`, policy bytes inline, byte-equal reconstruction, clean intake, diagnostics `{}`. I re-checked the line directly: the detector returns false. **Credential:** baseline refused; the (a) proxy prepares with the credential still retained. |

**Mechanism.** `secret_detected` (`admission/checks.py:151`) exempts an identity only as a **whole** string value
(`_IDENTITY_VALUES.fullmatch`, `:127`). Otherwise it flags any `[A-Za-z0-9+/=_.-]{20,}` token (`_TOKEN`, `:121`) of at
least 4.5 bits per character, unless the token is hex or a digest (`_EXEMPT`, `:124`). It also flags any credential
pattern.

A fingerprint's 43-character base64 body is flagged **when that token reaches the threshold**, as most do. A runner
key is hex, so it passes. The pending note's "the identity alone on its own line is not flagged" should read "the
identity as a whole string value is not flagged".

**Reach.** The `/1` path (`derivation/gate_core.py:166–199`) does two things:
- it adds an artifact row for every `sha256:` string `_record_refs` (`:239`) finds in a selected record and that is
  retained at the prefix;
- it copies the bytes inline (`_artifact_text`, `:254`).

Every envelope carries `ruleset.policy` (`ledger/schema.py:720`). The real producers stamp the in-force ruleset:
- `dispatcher/realize.py:337` and `:373`;
- `dispatcher/consult.py:114`;
- `dispatcher/checks.py:190`;
- `derivation/offers.py:36`;
- `admission/loss.py:43`.

Genesis retains the policy (`admission/genesis.py:447`). So the policy **enters** every cone that selects a record
made by a real producer. A native gate with required evidence always does.

Whether the showing then **fails** depends on the retained bytes:
- any human-ID token at or above the threshold;
- any credential pattern;
- any other high-entropy non-hex token.

It fails for most identities and not for all.

**The same mechanism, met three times.**
1. Slice 1 (`7B0-SLICE1-D9688C9D-CODEX.md:139–141`): a rendered section stored as an untyped string was refused, and
   the fixture was changed to the structured object.
2. Slice 2a codes (`7B0-SLICE2A-CODES-E9A3BEE0-CODEX.md:131`): re-expanding a historical core as text was refused.
   The repair was the skip at `gate_core.py:153–158`.
3. C1, now.

The shared cause is that the `/1` re-encodes typed or retained content as untyped text, which defeats the
grammar-based identity exemption. These records support a recurring mechanism, not a complete count of incidents.
Not established:
- whether a reachable retained JSON object with an embedded above-threshold identity exists on today's producers;
- the base64 branch, which requests cannot reach.

## 2. Reading: what the detector protected at this boundary

Every byte of a `/1` core is either derived from records and objects admitted at the named prefix, or a digest
reference (`qualification_ref`, `interpretation_ref`). The receipt is a separate new object, and it is scanned. So
at the core the detector can only:
- (i) refuse a false positive created by re-encoding; or
- (ii) re-find bytes already in the ledger that entered **without** the §24.1 check.

Case (ii) is real today. Genesis retains the policy and analyzer objects without the check that Manual §24.1(2)
requires for "every `LEDGER`-store object" (`genesis_violations` scans only pins and locators, `:95–98`). probe4 and
the Codex review both show a credential-bearing policy admitted. So the incidental rescan was, by accident, the
only point where those bytes were checked. Removing it (option A) without closing the entry check would weaken the
effective boundary. §6 owns that.

**Reconstruction.** `reconstruct_gate_core` compares canonical JSON byte for byte. A digest reference binds the
exact retained bytes by SHA-256, as an inline copy does. That is a content binding, not proof that a view displayed
the right content (§4.3, C1-P5). `context.ruleset` already binds the in-force policy digest
(`History.checkpoint_key`).

**The register's secret-scan U-row** (G2 workplan, near line 1041) accepts the detector as "fail-closed with a
human route back". Its reopen condition is "an effect that cannot be recovered". The pre-addendum `/1` meets that
condition for affected cones. Option A with §6 does not meet it.

## 3. Options compared

| Option | What it changes | Detector and effective boundary | Reconstruction and showing | Cost | Needs |
|---|---|---|---|---|---|
| **A. Reference transport (recommended).** Artifact rows `{source_record, source_slot, source_entry, asserter, artifact_ref, source_state}`. `retained_text` and `retained_encoding` are dropped. `source_state` is `RETAINED_UNTYPED` or `UNKNOWN`. Bytes are resolved on inspection under §4.3. The historical-core skip becomes a reference row. | The `/1` artifact variant and the inspection display. Preview and `/1`–`/3` are untouched. | The detector function is unchanged on every path. New request content is still scanned. Ledger bytes are not duplicated. **The effective boundary is kept only with §6:** the incidental rescan of entry-unscanned bytes is gone, and (b) must be closed or provisionally bounded. | Byte-equal reconstruction kept (probe4 proxy). The digest binds the bytes. The §4.3 display is bounded by §16.8 and §24.2. The core no longer grows with artifact size; the display's cost is remeasured (A12). | `gate_core` `/1` rows and the historical-core case; the display; the cache past `/24`; re-derived G12, A04, A10 and A12 cells; 2a.3 re-verification. A smaller change surface than the detector options; this is an estimate, not measured. | Detailing review and stakeholder acceptance for the `/1` delta. The §6 (b) disposition by the Admission/security owner. No Stage S row, register revision, Manual or catalogue text for the projection. |
| A′. Reference only for ruleset-cited objects, or drop the envelope `ruleset` citation | A narrower selector or row change | As A for policy | As A for policy | Leaves re-encoding of retained JSON and base64 in place, so a fourth local repair is likely. It also changes the frozen `selected-records-and-reachable-citations/1` selector. | The same review. Rejected. |
| A″. Typed transport (JSON and TOML parsed inline) | New typed members and a TOML adapter | The grammar exemption works | TOML comments are lost and floats or datetimes need handling. A second representation of policy competes with the retained bytes. | A larger adapter surface | The same review. Rejected. |
| B1. A shared exemption for exact `human:SHA256:<43>` substrings | `secret_detected` | Admits genuine public identities embedded in prose on every entry path and on `/1`–`/3`. That is a coverage change, not a demonstrated leak. It does not address retained JSON text or base64. | Kept (probe4 (b)) | A §24.1 D3 security change and an old-system mutation (G18). A credential in entry-unscanned bytes still refuses the affected cones, with no incident route. | §24.1 Manual/catalogue text, a register U-row reopen, Stage S. Not recommended. |
| B2. B1 scoped to `/1` text on `/4` | A gate-aware detector branch | Couples step 1 to the gate format | Kept | As B1 for the unscanned-bytes case | Register and detailing. Not recommended. |
| C. Exempt bytes equal to an already-retained object | Step 1 parses the core and matches stored digests | In effect it skips the rescan, with the same §6 dependency as A | Kept | Most complex; keeps the copies | Register and detailing. Not recommended. |
| D. Leave §4 | none | as today | as today | Showings are impossible for the affected cones: most identities, not every gate | It is the challenge itself |

**Recommendation: A**, conditional on §6. One reference rule removes the transport-created false-positive mechanism
behind all three incidents without changing the detector function. It also gives effect to §4's own reference
allowance for historical cores.

## 4. The proposed contract delta (replaces only the cited §4 text)

1. **Artifact row.** The third `disclosures` variant becomes `{source_record, source_slot, source_entry, asserter,
   artifact_ref, source_state}`.
   - `source_state` is `RETAINED_UNTYPED` when `artifact_ref.store` is `LEDGER` and the digest is retained at or
     before the named position (`missing_records.retained_objects`, prefix-bounded). Otherwise it is `UNKNOWN`.
   - No member carries the bytes.
   - Selection is unchanged: `_record_refs` and `missing_records.sources[].objects`.
2. **Historical cores.** Remove the skip. A retained earlier core reached by the scan gets an ordinary reference row,
   after every required current non-narrative row is projected. It is never expanded inline, recursively or
   otherwise. `earlier_decisions` keeps `core_format`.
3. **Inspection display (§16.8 and §24.2 bound it; the rest is delegated D4).**
   - The prepare summary and the gate inspector label the signed core apart from bytes they display. They resolve
     each `RETAINED_UNTYPED` row's bytes from the named prefix's retained objects through the integrity-checked
     store, as inert data.
   - Bytes are displayed only when the object has a §24.1 result with no hit:
     - request objects passed `verified_objects` at their intake;
     - for entry-unscanned objects (genesis policy and analyzers today), the security owner's repaired check of §6
       (b), applied to that object.
   - **No result** (an entry-unscanned object with no repaired check yet): show the strongest safe aggregate (digest,
     size, encoding) and the limitation "retained bytes not shown: §24.1 entry check not established".
   - **A hit:** never display the bytes. The producer refuses the showing before retention, naming the object digest
     and that a §24.2 human-gated incident is owed. It does not continue as if clean, and it does not invent an
     Admission code.
   - Absent bytes stay `UNKNOWN`.
4. **Unchanged:**
   - the nine top-level members;
   - every required current non-narrative row and typed slot (a digest never replaces a required semantic row);
   - provenance, selection and coverage;
   - `context`;
   - the other two row variants;
   - `gate_preview` output, whose slice-1 preview rows keep `retained_text`;
   - `/1`–`/3`;
   - `admission/checks.py`;
   - §4's "existing secret checks apply before signing and at intake". N7 stands.
5. **Drift.** A14 drift stays detailing §5's narrow comparison: `gate_material_projection`, meaning `missing_records`
   plus `required_evidence` (`gate_core.py:320–323`), source-object reach included. Removing artifact text neither
   adds nor removes material members, and it adds no latest-head rule.
6. **Version.**
   - Byte-equal reconstruction runs under the amended projection at its bound derivation version, past `/24`. Of C1
     and the end-10 build, whichever lands second takes the next number.
   - A pending scratch `/1` signed under the old adapters fails reconstruction with `REF_OBJECT` (A12).
   - Preview compatibility and the 2a.3 re-verification are explicit owed work.
   - No real-ledger `/1` exists: both ACCEPTs are stopped, with no production gate path.

## 5. Owned acceptance (specified, unexecuted)

Expected values come from §4 and the slice 2 detailing, never from production output. Use signed scratch fixtures,
the real Dispatcher run and the real Admission, prepare and inspector owners. Each identity used is **bound**, and
its base detector outcome is asserted in the test. Use deterministic keys, never random per-run fingerprints:
- `H_low`: Codex's 4.47-bit key, not flagged by the base detector;
- `H_high`: a fixed valid key whose fingerprint the base detector is asserted to flag.

These cells belong to the 2a.3 re-verification. Ordinary signed Q/U ACCEPT, support and discharge, salvage and other
2b obligations stay 2b's.

| ID | Contrast and expected result | Real owner |
|---|---|---|
| C1-P0 | **Discriminator pair on base code.** `RequiredShowing` with `H_low` after a real `REALIZE`, the assessment and the attestation: a fresh prepare succeeds with the policy bytes inline. The same with `H_high`: refused `SECRET_DETECTED`, localized to the policy row's `retained_text`. This fixes the challenge's conditional reach. | prepare → `gate_core` → `preparation_problems` |
| C1-P1 | Under §4, the `H_high` trajectory prepares. The policy row exists with `RETAINED_UNTYPED` and exactly the §4.1 members. Every artifact row (analyzers included) has no bytes. `preparation_problems` and `verified_objects` are empty, `reconstruct_gate_core` is byte-equal, and `gate_reference_diagnostics` for the matching ACCEPT gives `{}`. | as P0, plus the reconstruction and S-43 owners |
| C1-P2 | R43-1 drift with two **real** prepares (before and after the evidence) under §4: the old core gives `REF_GATE_SHOWING` and the fresh one gives `{}`. Replaces repair 2's disclosed limitation. | as P1 |
| C1-P3 | The policy names `H_high` in every identity-bearing key (`owner`, `adjudicators`, `acceptors`, `humans`, `gate_holders`, `cutover_holders`, `[identity] designated`, `[pem] acceptors`, `legacy_owners`): the showing passes. | as P1 |
| C1-P4 | A retained JSON object with `H_high` as a whole value, admitted at intake and cited in the cone, gets a reference row and the showing passes. The base detector is asserted to flag its canonical text. | Admission intake → `gate_core` |
| C1-P5 | **Display.** At an earlier named head, a request object (checked at intake) shows its exact bytes, labelled displayed rather than signed; G12's instruction-like object is shown inert. An object retained only after the named position is `UNKNOWN` there and its bytes are not shown. | prepare summary and inspector |
| C1-P6 | **An earlier core in the cone** (an earlier `GATE_DECISION`): it gets a reference row after the current rows; there is no inline or recursive expansion; its bytes are readable on inspection under §4.3; `core_format` is kept. | `gate_core`, inspector |
| C1-N1 | A credential in **new** request content (a record string, or an extra object) is still refused `SECRET_DETECTED` at prepare and at Admission intake. | `preparation_problems`, `request_problems` |
| C1-N2 | A hand-built `/1` that re-inlines `retained_text` (an unknown member), or that drops or alters a reference row, fails ACCEPT reconstruction with `REF_OBJECT` (A10). | S-43 owner |
| C1-N3 | `admission/checks.py` is byte-identical to base. The probe3 inputs give their base results. A `/1`–`/3` record with `H_high` embedded in prose is still refused `SECRET_DETECTED`; one with `H_low` embedded is not (both are base behaviour). `gate_preview` bytes are unchanged. | diff and fitness; step 1; preview |
| C1-N4 | **Display boundary, using `H_low` so the credential is the only trigger.** Genesis retains a policy with a synthetic credential pattern, using today's entry path (a **diagnostic** of the §6 (b) nonconformance, not an acceptance oracle). Under §4 with no repaired check, the policy's bytes are never displayed; the view states the limitation. With the §6 (b) check present, the producer refuses the showing, naming the object and that a §24.2 incident is owed. In no state is the credential shown, or the showing presented as clean. | inspector and prepare; §6 (b) owner |
| C1-N5 | **The prerequisite's receipt (the §6 (b) owner's cell, not C1's).** After the entry repair, that genesis is refused at entry, while policies naming `H_low` and `H_high` are admitted. | Admission genesis and the security owner |

**Mutants.**

| Mutant | Killed by |
|---|---|
| M1: re-inline the bytes for all rows, or for the policy row only | P1 |
| M2: A′ | P4 |
| M3: B1 | N3 |
| M4: data-dependent transport | P1's no-bytes assertion on the analyzers row |
| M5: drop the policy row | P1, and A04's pairing |
| M6: `RETAINED_UNTYPED` from the whole chain rather than the prefix | P5 |
| M7, the semantic mutant: show bytes, or override `UNKNOWN`, for an object retained only after the named position | P5 |
| M8: keep the historical skip, or expand an earlier core inline | P6 |
| M9: display an entry-unscanned object's bytes with no §24.1 result, or display a hit | N4 |

M7's scope: resolving a digest that is present in the prefix from a later, integrity-valid content-addressed store
gives identical bytes. That mutant is **equivalent** and recorded as such, not claimed killed. Never corrupt
digest-addressed bytes to manufacture a kill.

**Affected existing cells.** Re-derive their expected values from §4, not from output:
- G12 (`test_gate_core_slice2:200`) moves to P5;
- A04's pairing;
- A10's arbitrary object;
- A12.

**A12 must remeasure** core bytes, the display and inspection work (bytes resolved and shown), historical-object
traversal counts and time. When a bound prevents a complete required view, it must keep a refusal or an explicit
`UNKNOWN`, never silent truncation. Moving bytes out of the core establishes no total display, latency or storage
bound.

The slice-1 `test_gate_producer_slice1:158` stays a preview assertion and is unchanged.

## 6. The security dependency: three cases (one prerequisite)

**(a) Projection false positives.** These are repaired by §4 at the detailing owner. That is this addendum.

**(b) The entry-check nonconformance: an existing obligation, routed to the Admission/security owner.**
- Manual §24.1(2) requires the bounded checks "over every string-valued record field and every `LEDGER`-store
  object", with a hit rejected.
- Genesis retains the policy and analyzer objects without them. Phase G 8a's narrowing (R-B3) concerned pins and is
  no exemption for the policy object.
- This is D4 nonconformance to an existing obligation. It is not a new design question; it was newly discovered here.

The obligation is realizable without false positives on identities, so no challenge to it is raised. The proposal
for the owner:
- the system credential patterns over the raw bytes;
- the entropy check over the parsed policy values, where values whose grammar is an identity or digest stay exempt as
  §24.1 says;
- the entropy check over non-value text, comments included, with no substring identity exemption. A comment naming
  a high-entropy identity is refused fail-closed, with the human route of editing the comment. Exempting comment
  content would narrow the stated raw-object coverage and needs an explicit semantic disposition, not an
  implementation default.

The analyzers object is canonical JSON, checked as parsed.

Existing ledgers are not re-adjudicated. An already-retained hit is case (c).

**Adoption** is bounded by static inspection: `Admission.admit_lifecycle` refuses kinds outside `_HEAD_KINDS`,
`RECOVERY_STATES` and the opted-in `OPT_IN_LIFECYCLE` (`admission/engine.py:1027–1028`, `:2022–2036`).
`RULESET_ADOPTION` is in none of them, so no current writer retains a new policy object that way. A future adoption
writer owes the same check, as separate, unexecuted qualification.

**(c) An already-retained real secret: a §24.2 incident.** This is human-gated under the security owner (§24.2 items
1–2: Admission halts for the affected ledger; rotation does not wait). Its bytes are never displayed (§4.3, §16.8).
A showing is not produced as if clean. Remediation (`REDACTION_NOTICE` or a replacement lineage) is the incident
owner's decision, not this addendum's.

**Prerequisite.** Before 2b's positive showings, meaning before the gate ACCEPT stops lift and before any
unqualified C1 or 2b readiness claim, one of these must hold:
- (b) is closed at its owner, with C1-N5 as the receipt; or
- the owner explicitly authorizes a provisional boundary.

A possible provisional boundary, for the owner to accept or reject:
- signed scratch fixtures only (F1 already refuses `GATE_DECISION` on a real ledger);
- display withholds every entry-unscanned object, as in §4.3;
- the producer applies the credential patterns alone to entry-unscanned objects in the cone, refusing per §4.3 on a
  hit;
- the entropy coverage gap is disclosed in every 2b receipt.

The §4 implementation and its 2a.3 re-verification may proceed before the prerequisite; lifting the stops may not.

## 7. Historical applicability and limits

- **PEM.** The Codex review validated the accepted publication (`origin/main` `af02a1ac`, schema valid, 5 families)
  and recorded the Historical Applicability Set: DS-001 `REVIEW_REQUIRED`; PC-001, FF-001, SP-001 and SP-002
  `NOT_APPLICABLE`; SSDS coverage `UNINITIALIZED`. I adopt that set. My earlier keyword search proves no absence. The
  recurrence evidence comes from the qualification records.
- **Not examined.**
  - An implemented §4 or §4.3 display; the (a) proxy is a mechanism contrast only.
  - The §6 (b) repair.
  - Adoption end to end.
  - Recovery by later cones, adoption or lineage.
  - Whether a reachable retained JSON object with an embedded above-threshold identity exists today.
  - Real-ledger policies.
  - Any 2b cell.
- No production-scale claim. Q37 and N9 are independent of this addendum.

## 8. Repair 1 record (Codex Astra NO-PASS on `29ba7ad6`)

| Finding | Disposition |
|---|---|
| B1, universal reach overstated | **Accepted.** Reach restated as identity-dependent (§0, §1, §3 D). The challenge is narrowed to the fixed-cone form. "Every later showing on that ledger" is withdrawn. The bound `H_low`/`H_high` pair is added as C1-P0, and C1-N3 is fixed. |
| B2, entry-check gap and display exposure | **Accepted.** C-C1-1 is withdrawn as a "new question". Cases (a), (b) and (c) are separated (§6): (b) is an existing §24.1(2) obligation routed to the Admission/security owner, (c) a §24.2 incident. The display is bounded by §16.8 and §24.2 (§4.3). The prerequisite is added. The "blocks neither C1 nor 2b" claim is dropped. The old N4 is replaced by a diagnostic plus a boundary cell (C1-N4) and the owner's receipt (C1-N5). |
| Note: option A acceptance conditions | Accepted: §4.4 (required rows), §4.3 (identity binding, signed versus displayed), §4.5 (narrow drift, C1-P2), §4.6 (version, old cores, preview, 2a.3). |
| Note: "cheaper than any detector change" is unmeasured; B1 is a coverage change, not a demonstrated leak | Accepted: §3 reworded. |
| Note: test bound identities | Accepted: `H_low`/`H_high` bound, with asserted base outcomes. |
| Note: M8 needs a named cell | Accepted: C1-P6. |
| Note: M7 may be equivalent | Accepted: semantic M7 killed by P5; prefix-honoring later-store lookup recorded as equivalent. |
| Note: A12 must remeasure display and traversal work | Accepted: §5. |
| Note: comment exemption needs a disposition; adoption is not a current route | Accepted: §6 (b). |
| Note: the (a) proxy is not option A | Accepted: §1 and §7. |
| Note: PEM | Accepted: Codex's Historical Applicability Set adopted (§7). |
