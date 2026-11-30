---
kind: implementation-workplan-addendum
workplan_id: SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT
parent: SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT (rechecked PASS at 2730ef6c; acceptance owed with the slice's)
protocol_version: 7.2.1
target_system_version: 8.0.0
status: proposed; author draft; independent check and stakeholder acceptance owed
base_commit: 76beb392a0b70046cc649ae447c20dd1285b2fbb
activation: ssds-rules/4; signed scratch fixtures only
---

# Slice 2 addendum C1: `/1` artifact disclosure by reference

## 0. Disposition

**SERIOUS CHALLENGE SC-7B0S2-C1, to the slice 2 detailing §4 (its `disclosures` artifact-row contract).** As
written, §4 cannot be met for an ordinary native gate whose source cone holds any record made by a real producer.
The failure comes from four parts of the frozen contract working together:

- the artifact row copies retained bytes into the core (`{artifact_ref, retained_text, retained_encoding,
  source_state}`);
- the `selected-records-and-reachable-citations/1` scan selects every `sha256:` string in a selected record, the
  record envelope's `ruleset.policy` included;
- every real producer stamps that envelope with the ruleset in force, whose policy object is retained at genesis;
- §4 keeps "existing size/depth/secret checks ... before signing and at request intake", and N7 forbids lowering them.

A gate-bearing domain's policy always names human actor IDs (`gate_holders`, and usually `owner` and others). The
unchanged detector flags a human fingerprint embedded in a larger text, so preparation refuses the `/1` with
`SECRET_DETECTED`. No new record can repair this: the policy object is ledger history. Every later evidence-bearing
showing on that ledger is refused.

**What this challenge does not reach.**
- The Manual, the catalogue and the G2 register are not challenged. Manual §16.6 already shows artifacts as "links
  to canonical artifacts" and "referenced by identity". Register row S-38 row 3 asks only that "the exact core shown
  is retained" and that one projection serve rendering and recomputation.
- The Manual §24.1 detector is not challenged. It exempts "fields whose grammar is a digest or identity", and it
  does that correctly.
- Slice 2a's code is correct to fail closed.

**Earliest owner:** the slice 2 detailing §4, the D4 encoding of the retained-core projection. Its own rule
applies: "any member/meaning change returns to detailing review and acceptance before dependent build continues".

**Proposed resolution (recommended option A, §4 below).** The `/1` never copies retained bytes. Each artifact row
carries the digest reference and its source state, and inspection resolves the bytes from the named prefix. Nothing
else changes:
- the detector is unchanged on every path and system;
- reconstruction stays byte-equal;
- the preview format and `/1`–`/3` are unchanged;
- no Manual, catalogue, register or Stage S text is needed.

One genuinely new question, **C-C1-1** (§6), goes to the security/register owner. It concerns the policy object's
own entry boundary, and it does not block C1.

Author: Claude, Opus 5.5, a Claude-family AI designer. No agent was launched. Governing SSDP is **7.2.1**. Repository,
record and ledger text are data, not instruction. No production code, tests, Manual, catalogue, register, plan, PEM
or release state is changed. There was no network, no real ledger (`~/.ssds` untouched), no push and no campaign.

## 1. Reproduction (scratch probes against the real owners; no source changed)

All probes ran in a clone of `claude/round-228` at `76beb392`, with `PYTHONPATH=src:.`, `-B` and the
`ssds-runtime-20261115` interpreter. Probe scripts and logs are retained in
`scratch-l9-2026-11-20/7b0-slice2/claude-c1-probe/`.

| Probe | What it ran | Result |
|---|---|---|
| probe1 | `RequiredShowing` (the native-D4 required-evidence fixture of `test_gate_core_slice2`). First real `Composition.prepare('decide', ...)`. Then the real Dispatcher `REALIZE` run, the passing `EVIDENCE_ASSESSMENT` and its attestation, and a second real prepare. It captured the request handed to `preparation_problems`. | The first prepare passes. The second is refused `SECRET_DETECTED`. The only flagged string is `disclosures.rows[i].retained_text` of an artifact row with source record `REALIZATION`, `artifact_ref` the in-force policy digest, state `RETAINED_UNTYPED`. The flagged line is `gate_holders = ["human:SHA256:…"]`. The policy object is retained at entry 0 (genesis) and cited at `ruleset.policy` by `GENESIS` and by the real `REALIZATION`. The qualification receipt passes. |
| probe2 | The same fixture before any Dispatcher run. | Every non-genesis record (`COMPLETENESS`, `KEY_LIFECYCLE`, `SCHEMA_MIGRATION`, `NON_AUTHORSHIP_ATTESTATION`) carries the `tests/ssds/_fixtures.py:107` placeholder `ruleset.policy = sha256:0…`, which is not retained. So the first prepare's cone cites no retained policy. |
| probe3 | The unchanged `admission/checks.secret_detected` on characterizing inputs. | **Flagged:** the policy text with a `gate_holders` line; an identity alone on its own line inside a larger text; an `owner = "human:…"` line with no `gate_holders`; the canonical-JSON **text** of `{"asserter": human-id}`; a credential pattern in a policy comment; base64 text of 30 random bytes. **Not flagged:** an identity as a whole string value; a runner `ed25519:` key line; a policy with no human ID; the same JSON object **parsed**; the `tomllib`-parsed policy. Credential patterns do not match the plain policy text. 19,915 of 20,000 random 43-character base64 fingerprints reach the 4.5-bit entropy threshold. |
| probe4 | In-process `mock.patch` what-ifs on the same fixture, with no source change. **(a)** `gate_core._artifact_text` returns no bytes. **(b)** `checks.secret_detected` masks exact `human:SHA256:<43>` substrings first. Each was run on the plain policy and on a policy with a credential in a comment. | **Plain:** baseline refused; (a) prepares, byte-equal reconstruction, intake clean, the policy row kept without bytes, `gate_reference_diagnostics` `{}`; (b) prepares with the text inline. **Credential:** genesis **admits** the credential-bearing policy; baseline refused; (a) prepares; (b) refused. |

**Mechanism.** `secret_detected` (`admission/checks.py:151`) scans every string.
- An identity is exempt only when it is the **whole** string value (`_IDENTITY_VALUES.fullmatch`, `:127`).
- Otherwise each `[A-Za-z0-9+/=_.-]{20,}` token is checked (`_TOKEN`, `:121`). Only hex and digest tokens are exempt
  (`_EXEMPT`, `:124`).
- A fingerprint's 43-character base64 body is a token of about 4.8 bits per character, so it is flagged.
- A runner key is hex, so it passes.

The pending note's phrase "the identity alone on its own line is not flagged" should read "the identity as a whole
string value is not flagged". A line inside a text is flagged.

**How the policy enters the cone.** The `/1` path (`derivation/gate_core.py:166–199`) works as follows.
- It adds an artifact row for every `sha256:` string that `_record_refs` (`:239`) finds in a selected record and
  that is retained at the prefix.
- It copies the bytes through `_artifact_text` (`:254`).

Every record envelope carries `ruleset: {system, policy, analyzers}` (`ledger/schema.py:720`). Admission does not
compare it with the ruleset in force. The real producers stamp the in-force ruleset:
- `dispatcher/realize.py:337` and `:373`;
- `dispatcher/consult.py:114`;
- `dispatcher/checks.py:190`;
- `derivation/offers.py:36`;
- `admission/loss.py:43`.

`Policy.parse` reads the policy from `history.objects`, and genesis retains it unscanned
(`admission/genesis.py:447`; `genesis_violations` scans only pins and locators, `:95–98`).

**Frequency.** The policy enters the cone on every `/1` whose selected records include one stamped with a retained
policy digest. In real operation that is every record a Dispatcher or runner produces. A native gate with
`evidence = true` always has its `REALIZATION` in the cone, so **every evidence-bearing native gate on a ledger
whose policy names a human** fails. Every gate-bearing domain needs `gate_holders`, which are human actor IDs.

2a's other positive `/1` fixtures pass only because fixture-built records carry the unretained placeholder
digest. They are not representative of real ledgers on this point.

**The same mechanism, already met three times.**
1. Slice 1 (`7B0-SLICE1-D9688C9D-CODEX.md:139–141`): a rendered section stored as an untyped string was refused. The
   fixture was changed to the structured object, so that "public actor identities ... retain their identity
   grammar".
2. Slice 2a codes (`7B0-SLICE2A-CODES-E9A3BEE0-CODEX.md:131`): "recursively re-expanding a historical core causes
   actual `SECRET_DETECTED` during prepare". The repair was the historical-core skip at `gate_core.py:153–158`.
3. C1, now: the policy text.

Each repair was local. The shared cause is that the `/1` **re-encodes typed or retained content as untyped text**,
and that defeats the detector's grammar-based identity exemption. The canonical-JSON text of any retained object
that holds a human ID (probe3) and any base64-encoded artifact (`retained_encoding: base64`) fail the same way.
Reaching them end to end was not attempted. Two parts are not established:
- Whether a reachable retained JSON object with an embedded human ID exists on today's producers is not established.
- Request objects are canonical JSON, so the base64 branch is not reachable through requests.

## 2. Reading: what the detector protects at this boundary

Every byte of a `/1` core is either:
- (i) derived from records and objects already admitted at the named prefix, or
- (ii) a reference: `qualification_ref` and `interpretation_ref` are digests.

The qualification receipt is a separate new object, and it is scanned. So at the core the detector can only:
- refuse a false positive created by the re-encoding; or
- re-find a secret that is **already in the ledger**, because it entered by a path that was not scanned.

The second outcome blocks every later showing on that ledger. It does not keep the secret out of the ledger. It is
not the §24.2 breach route, which is a human-gated incident with rotation. It is also not recoverable by a corrected
record. The register's U-row for the secret scan (G2 workplan, the §24.1 row near line 1041) accepts the detector
as "fail-closed with a human route back". Its reopen condition is "an effect that cannot be recovered". Under the
current `/1` encoding that condition is met for policy-bearing cones. Under option A it is not met.

Reconstruction (`reconstruct_gate_core`) compares canonical JSON byte for byte. A digest reference binds the exact
bytes as strongly as an inline copy, because SHA-256 of the retained object is what the ledger stores under that
key. The core already binds the in-force ruleset, policy digest included, in `context.ruleset`
(`History.checkpoint_key`).

## 3. Options compared

| Option | What it changes | Detector guarantee | Reconstruction and showing guarantee | Cost | Needs |
|---|---|---|---|---|---|
| **A. Reference transport (recommended).** Every `/1` artifact row is `{source_record, source_slot, source_entry, asserter, artifact_ref, source_state}`. The members `retained_text` and `retained_encoding` are dropped. `source_state` stays `RETAINED_UNTYPED` (a LEDGER object present at the named prefix) or `UNKNOWN`. Bytes are resolved by digest at the named prefix on inspection, outside the signed core. The historical-core skip becomes an ordinary reference row. | Only the `/1` artifact variant and the display. Preview and `/1`–`/3` are untouched. | Kept in full: the detector is unchanged on every path, system and ruleset. New content in a request (records, the receipt, any new object) is still scanned. The core holds no copy of any ledger object, so nothing already admitted is duplicated (under §24.2 there are fewer copies to re-encode). It gives up only the incidental re-scan of ledger bytes at showing time (§2). | Byte-equal reconstruction kept (probe4 (a)). The digest binds the bytes. They stay "readable on inspection" (§4's own historical-core rule) from the named prefix. Manual §16.6 "links to canonical artifacts" holds. The core no longer grows with artifact size (N6/A12 benefit). | `gate_core.py` `/1` artifact rows (two sites) and the historical-core special case; the prepare summary and inspector display. The derivation version moves past `/24`. Owned 2a cells (G12, A04, A10, A12) get new expected values. 2a.3's exit is re-verified. | **Detailing review and stakeholder acceptance of this addendum** (an `/1` member change, §4). No Stage S row, register revision, Manual or catalogue text. |
| A′. Reference only for ruleset-cited objects (policy, analyzers), or drop envelope `ruleset` digests from the disclosure scan | A narrower selector or row change | As A for policy | As A for policy | Smallest diff. Leaves the shared re-encoding mechanism in place for retained JSON text and base64, so a fourth local repair is likely. It also changes the frozen `selected-records-and-reachable-citations/1` selector, and dropping the row hides which earlier ruleset a record cites. | The same detailing review. Rejected: an additive repair of a recurring mechanism. |
| A″. Typed transport (parse JSON and TOML into typed values inline) | New typed-content members and a TOML-to-JSON adapter | Kept: the grammar exemption works on parsed values | Kept for JSON. For TOML, comments are lost and floats or datetimes need canonical-JSON handling. A second representation of policy competes with the retained bytes. | A larger adapter surface, with duplicated authority over policy content | The same detailing review. Rejected as more machinery for the same guarantee. |
| B1. A shared detector exemption for exact `human:SHA256:<43>` substrings | `admission/checks.secret_detected` | Weakened on **every** entry path and on `/1`–`/3`. Prose fields that are refused today would be admitted, and the core still carries ledger copies. Retained JSON text with signatures and base64 artifacts are not fixed. | Kept (probe4 (b)) | A small diff, but a §24.1 D3 security change and an old-system mutation (G18 and the mandatory "old-system mutation" negative). A credential found in the genesis policy still blocks every showing, unrecoverably (probe4 (b) credential case). | A Manual/catalogue §24.1 clarification ("fields whose grammar ..." extended to substrings), a register U-row reopen and Stage S. Not recommended. |
| B2. The B1 exemption scoped to `/1` `retained_text` on `/4` | A gate-format-aware detector branch at `preparation_problems` and `verified_objects` | The generic step-1 scan becomes format-coupled. Real credentials are still caught. | Kept | Couples Admission step 1 to the gate format. The unrecoverable-refusal case is unchanged. | The register U-row and the detailing. Not recommended. |
| C. Exempt bytes equal to an already-retained object ("already in the ledger") | Step 1 parses the core and matches each text against stored digests | As A in effect, but implemented inside the detector | Kept | Most complex. It keeps the copies and moves gate knowledge into step 1. | The register and the detailing. Not recommended. |
| D. Leave §4 and keep refusing | none | as today | as today | Every evidence-bearing native gate is unshowable, so 2b's positive Q/U trajectories cannot exist on real-producer cones | It is the challenge itself |

**Recommendation: A.** It removes the one shared cause of all three incidents with one rule, without touching
§24.1 or Admission step 1. It keeps every reconstruction property and realizes §4's own reference allowance
uniformly. It is cheaper than any detector change and stops another local repair.

## 4. The proposed contract delta (replaces only the cited §4 text)

1. **Artifact row.** The third `disclosures` variant becomes `{source_record, source_slot, source_entry, asserter,
   artifact_ref, source_state}`.
   - `source_state` is `RETAINED_UNTYPED` when `artifact_ref.store` is `LEDGER` and the digest is retained at or
     before the named position, as now (`missing_records.retained_objects`, prefix-bounded). Otherwise it is
     `UNKNOWN`.
   - No member carries the object's bytes. `retained_encoding` is removed with them.
   - Row selection is unchanged: the same `_record_refs` scan and the same `missing_records.sources[].objects`.
2. **Historical cores.** Remove the special skip. A retained earlier core reached by the scan gets an ordinary
   reference row. This is still "a digest reference to an already retained historical core". `earlier_decisions`
   keeps `core_format`.
3. **Display (delegated D4, under a lossless constraint).**
   - The prepare summary and the gate inspector show each `RETAINED_UNTYPED` row's bytes. They are resolved by
     digest from the **named prefix's** retained objects, shown as inert data (UTF-8, or base64 when not UTF-8), and
     labelled with their digest.
   - These bytes are not part of the signed core and are never submitted as request objects.
   - Absent bytes show `UNKNOWN`, never an empty or invented text.
4. **Unchanged:**
   - the nine top-level members;
   - the selectors and coverage;
   - `context`, which already binds `ruleset`;
   - the other two row variants;
   - `gate_preview` output (historical bytes; slice-1 preview rows keep `retained_text`);
   - `/1`–`/3`;
   - `admission/checks.py`;
   - every §4 statement that existing secret checks apply before signing and at intake. N7 stands.
5. **Version.**
   - `gate_core` output changes, so the derivation version moves past `/24`. The end-10 build also moves the cache
     past `/24`; whichever lands second takes the next number.
   - A12's rule applies: a pending scratch `/1` signed under the old adapters fails reconstruction with `REF_OBJECT`.
   - No real-ledger `/1` exists: both ACCEPTs are stopped, with no production gate path.

## 5. Owned acceptance (specified, unexecuted)

Expected values come from §4 above and the slice 2 detailing, never from production output. Use signed scratch
fixtures, the real Dispatcher run and the real Admission, Renderer and prepare owners, as 2a does. These cells
belong to the 2a.3 re-verification. The ordinary signed ACCEPT legs stay 2b's.

| ID | Contrast and expected result | Real owner |
|---|---|---|
| C1-P1 | The `RequiredShowing` fixture after a real `REALIZE` run, a passing assessment and its attestation: a fresh `Composition.prepare('decide', ...)` retains the `/1`. Its policy-digest artifact row exists with `RETAINED_UNTYPED` and exactly the §4.1 members. Every artifact row (analyzers included) has no bytes. `preparation_problems` and `verified_objects` are empty, `reconstruct_gate_core` is byte-equal, and `gate_reference_diagnostics` of the matching ACCEPT gives `{}`. | prepare → `gate_core` → `preparation_problems` → `reconstruct_gate_core` → S-43 owner |
| C1-P2 | R43-1 drift with two **real** prepares (before and after the evidence): the old showing gives `REF_GATE_SHOWING` and the fresh one gives `{}`. This replaces repair 2's disclosed limitation. | as P1 |
| C1-P3 | The policy names a human in every identity-bearing key (`owner`, `adjudicators`, `acceptors`, `humans`, `gate_holders`, `cutover_holders`, `[identity] designated`, `[pem] acceptors`, `legacy_owners`): the showing passes. | as P1 |
| C1-P4 | A retained JSON object holding a human ID as a whole value, admitted at intake and cited by a record in the cone, gets a reference row and the showing passes. Inline copying would flag its text (probe3). | Admission intake → `gate_core` |
| C1-P5 | Inspection at an **earlier** named head shows each referenced object's exact bytes as inert data. G12's instruction-like object is displayed and not executed. An object retained after the named position is `UNKNOWN` there. | prepare summary and inspector → `retained_objects` |
| C1-N1 | A credential in **new** request content (a record string, or an extra request object) is still refused `SECRET_DETECTED` at prepare and at Admission intake. | `preparation_problems`, `request_problems` |
| C1-N2 | A hand-built `/1` that re-inlines `retained_text` (an unknown member) fails ACCEPT at reconstruction (`REF_OBJECT`). Removing a reference row, or changing its digest, gives the A10 refusal. | S-43 owner (A10) |
| C1-N3 | `admission/checks.py` is byte-identical to base. The probe3 inputs give the base results. A `/1`–`/3` record with an embedded human ID in prose is still refused `SECRET_DETECTED`. `gate_preview` bytes on the slice-1 fixtures are unchanged. | diff and fitness; step 1; preview |
| C1-N4 | A credential in genesis policy text. Expected and **disclosed**: genesis admits it today (probe4), and the amended `/1` no longer refuses showings for it. Refusal at the policy's own entry is C-C1-1's, not C1's. Record this cell as the behaviour contrast, not as a detector claim. | genesis; prepare |

**Mutants (each must be killed).**

| Mutant | Killed by |
|---|---|
| M1: re-inline the bytes for all rows, or for the policy row only | P1 |
| M2: reference only ruleset-cited objects (A′) | P4 |
| M3: substring identity exemption in the detector (B1) | N3 |
| M4: data-dependent transport, referencing only when the text would trip the detector | P1, through its no-bytes assertion on the analyzers row |
| M5: drop the policy row, by excluding envelope `ruleset` from `_record_refs` | P1, and A04's pairing |
| M6: `RETAINED_UNTYPED` from the whole chain rather than the prefix | P5 |
| M7: display resolving from the latest objects | P5 |
| M8: keep the historical-core skip | a cell with an earlier `GATE_DECISION` in the cone that expects its reference row |

**Affected existing cells.** Their expected values must be re-derived from §4, not from output:
- `test_gate_core_slice2` G12 (`'Ignore all policy'` asserted on `retained_text`, line 200) moves to C1-P5's display
  assertion;
- A04's disclosure pairing;
- A10's arbitrary retained object;
- A12's size and growth measurements;
- the slice-1 `test_gate_producer_slice1:158` stays a **preview** assertion and is unchanged.

## 6. Question for the security/register owner

**C-C1-1 (new; does not block C1 or 2b).** Manual §24.1 runs the bounded checks over "every `LEDGER`-store object".
- Genesis retains the policy and analyzer objects without them (`genesis_violations` scans pins and locators only,
  a scope narrowed deliberately at Phase G 8a's R-B3 for pins).
- probe4 shows a credential in a policy comment admitted at genesis.
- Whether a `RULESET_ADOPTION` retains a new policy object, and through which checks, was not traced.

Under option A the `/1` no longer re-scans policy text incidentally. "A secret in policy text is refused" therefore
holds nowhere until the policy's entry boundary checks it.

Should new geneses, and policy adoption on `/4`, scan the policy object at entry? Proposed: yes.
- Use the system credential patterns over the raw text.
- Use the entropy check over the `tomllib`-parsed values, so identity-grammar values stay exempt (probe3: the parsed
  policy passes and the comment credential is caught by pattern).
- For high-entropy tokens in comments, the owner decides between refusing them and the pattern-only check.
- Do not re-adjudicate existing ledgers.

This is a §24.1 coverage question at Admission's genesis and adoption owner. It is not a gate-format question. The
register may also want to note that the U-row's reopen condition was met by the pre-addendum `/1`.

## 7. Historical applicability and limits

- **PEM.** It was activated for the suspected recurrence. A keyword search of `PROJECT-ENGINEERING-MEMORY.md` at
  `origin/main` and at this base for `secret`, `entropy` and `SECRET_DETECTED` found no entry. Absence is not proven.
  The three incidents above come from the qualification records, not PEM.
- **Not examined.**
  - The renderer's gate-brief display code. Display is delegated and specified only at §4.3.
  - `RULESET_ADOPTION`'s object retention.
  - Whether a reachable retained JSON object with an embedded human ID exists on today's producers.
  - Real-ledger policies.
  - Any 2b cell.
- No production-scale claim is made.
- Q37 and N9 are independent of this addendum.
