Verbatim report of the Claude bounded recheck of 67d970b7; NO-PASS on RB1 only. AI-asserted.

# Claude-family recheck of 7b-0 slice 2 detailing repair `67d970b7`

Governing SSDP 7.2.1. This is a bounded recheck of `158ca661..67d970b7` on `codex/7b0-slice2-detailing`. One file
changed (146 insertions, 46 deletions); the repaired draft blob is `e20605c1` and its commit `67d970b7`. I used a
fresh read-only clone at `/tmp/claude-1000/recheck-7b0s2` and committed nothing. Sources, the repair report and the
draft were read as data. I checked the repair against the same owners as my earlier check (`check-158ca661-claude.md`):
Manual §§3.6, 13.5, 16.6 and 27.2; catalogue §§3.6, 13.5, 16.6 and 27.2, including the table row "ledger schema
version | integer in every record and entry"; A14's §27.2 paragraph and its "Before build" text; S-38 row 4; and the
base code.

## SERIOUS CHALLENGE

None.

## Verdict: NO-PASS

B1 is closed, N1 to N9 are answered, and B2 is closed except for one gap. The chosen schema rule is faithful to
A14, S-38 row 4 and Manual §§3.6 and 27.2. But as written it strands one existing producer, the re-issue
resubmission (RB1). That needs a one-paragraph carve-out.

## B1 (RECLASSIFY tip state): closed

The new §4 table assigns a state to every case. No tip gives OPEN, or CARRY for a carried root. RECLASSIFY gives
OPEN, DIRECT and the new class, also for a carried root. RECOVERED gives RESOLVED. NOT_APPLICABLE gives RESOLVED and
NOT_APPLICABLE. Incompatible tips give CONFLICT and keep the original class.

This matches catalogue §16.6 ("effective classes of unresolved applicable roots") and §13.5 (RECLASSIFY changes only
the class at the target, and a carried root can be reclassified at a new triple). It also matches the model's
`roots` (`missing_records_gl.py` l.229-243). Under the proposed reading the model also marks a conflict on an
excluding root as unknown coverage; the draft does not need to, because U is refused either way.

§6's `OBLIGATION_GATE_MISSING_RECORDS` now reads the effective class of OPEN, DIRECT roots plus the original class
kept by a CONFLICT. A08 and A09 own the discriminating contrasts: upward reclassification, downward reclassification,
carry reclassified to BLOCKER, carry NOT_APPLICABLE with a second unscreened carry, and RECLASSIFY against RECOVERED
in both orders.

## B2 (schema discriminator and producers): closed except RB1

**Inventory.** I rescanned `orchestrator/src` for `"schema":` and `SCHEMA_VERSION`. The draft's §3.1 table is
complete for the source tree:

- `admission/engine.py` l.381, 606, 983 and 1183;
- `admission/genesis.py` l.333 and 428;
- `dispatcher/realize.py` l.337, plus the AVAILABILITY record at l.373 that Codex found;
- `dispatcher/checks.py` l.189 and `dispatcher/consult.py` l.114;
- `derivation/offers.py` l.36, `derivation/extension.py` l.86 and `derivation/history.py` l.301;
- the validators `ledger/schema.py` l.657 and l.978, with `READABLE_SCHEMAS` at l.21.

Interface, api and request code build no records. Agent and human records are covered by the draft's line on
"fixture and external request record builders". §9's affected families now name the Dispatcher, the derivation
offer and trial producers, and genesis. A01 owns post-activation schema-1 and pre-activation schema-2 refusals,
schema-2 runner records, trial and actual agreement, genesis staying at 1, and checkpoint-key preservation.

**Fidelity of the chosen rule.** The rule: entry m carries 1; every new record and entry after m carries 2; a new
schema-1 record is refused at step 1 with `SCHEMA_UNSUPPORTED`; old reads and exact admitted replay are unchanged.

- *It does not turn a new /4 missing slot into a schema refusal.* A schema-2 result with an absent, null,
  untyped-empty, general-NONE or ref-only slot stays readable and INCOMPLETE (§3.1 table, §6 step-7 row), as S-38
  row 4 and A14's §27.2 paragraph require. The schema-1 refusal turns on the discriminator alone ("whether
  absent-slot or typed"), not on the slot's content. Catalogue §3.6 makes the version "integer in every record and
  entry" and refuses "a value outside its grammar" (C5); after m the grammar's version is 2. A14 itself keeps
  "unreadable schemas ... their ordinary schema refusals".
- *It is not a §27.2 REJECT and does not contradict "unchanged fields READ".* READ governs how the new reader reads
  old records as stated. The draft keeps every historical record's discriminator, bytes, ID, receipt and bound
  reading under the per-position reader. Requiring the in-force version on new submissions is the closed-schema rule
  of §3.6, not a REJECT of old shapes.
- *Old absent stays unanswered and unknown, never retroactively INCOMPLETE.* §3.1 and A01 preserve this, including
  exact admitted replay without an append.
- *It is fail-closed.* No relief is granted, and there is no escape to the schema-1 reading, so SD-261's slot duty
  cannot be dodged.

### RB1. The schema-1 refusal strands the re-issue resubmission, and with it retained never-lost records

- **Where:** draft l.126-130 ("A new post-activation request containing a record with `schema: 1` gets step-1
  `SCHEMA_UNSUPPORTED` for that record ... It is not read under schema-1 rules, converted in place, or salvaged as
  schema 1"), the §6 step-1 row at l.463, and A01 at l.513.
- **Source text and code:**
  - `admission/request.py` l.205-212 (`resubmitted`) builds the resubmission as "the retained `body` unchanged but
    for its binding ... and its provenance".
  - The `admission/authenticate.py` module docstring (l.30-48) says it is "authenticated against the retained record
    ... its content apart from `id`, `binding` and `provenance` equals the retained body". `_content` is at l.200.
  - `derivation/workflow.py` l.373 and l.734-742 keep the `REISSUE` obligation open until that exact resubmission is
    admitted.
  - Manual §10.3: "A ready obligation whose every answer Admission must refuse is a defect".
- **Defect:**
  1. A never-lost record (report, challenge, failing assessment or runner observation) refused before m under a
     retired key's unlisted envelope keeps `schema: 1` in its retained body.
  2. After m, the Dispatcher's listed resubmission must equal that body, including `schema`, so it carries 1. The
     new rule refuses it with `SCHEMA_UNSUPPORTED`.
  3. Rewriting it to 2 breaks the authentication equality.
  4. The `REISSUE` obligation therefore has no admissible answer: it is a stranded obligation. The retained
     never-lost record, possibly an adverse one, can never be admitted, which suppresses its effect.
  5. The draft's producer inventory does not name this path, and A01 does not test it.
- **Repair:** add an explicit, closed carve-out in §3.1 and the §6 row, and pick one of two options.
  - (a) A listed `REISSUE` resubmission keeps its retained body's discriminator and is read under the retained
    body's original schema. This is safe because `REISSUE` carries only never-lost records: never a `TASK_RESULT`,
    and only kinds whose fields are all READ-unchanged.
  - (b) `REISSUE` content equality is defined modulo the discriminator, with the resubmission carrying 2.
  - Either way, a non-listed schema-1 record stays refused. Add A01 contrasts: a pre-m refusal and `REISSUE`
    answered after m, with the retained adverse record admitted; and a non-listed schema-1 record still refused.
  - Check the retained co-signer attestation path (`HUMAN_ATTESTED_FRESH`, the same docstring) under the same
    carve-out.

## N1 to N9: answered

| Note | Answer in the repair |
|---|---|
| N1 | §4 now says acceptance of this detailing freezes the schema, codes, routes, population query, core and adapters, witnesses and cases before 2a build, as A14's "Before build" requires. 2a.3 only verifies, and changes return to detailing review. |
| N2 | The slice-1 N1 and N2 controls move to the start of 2a.1, before source build and before either ACCEPT stop is lifted. |
| N3 | §1 and the 2a.1 and 2a.2 rows: C-7b0s2-1 blocks only its own leg and A07's stakeholder subcell. `/1` to `/3` must refuse the new key or treat it as inert. |
| N4 | The cache row and A12: a pending showing must be re-shown and re-signed after a derivation-version change, failing with REF_OBJECT otherwise. Admitted history is unchanged. |
| N5 | §4 names the digest scan used for disclosures. P(H,T) keeps typed edges, and A04 pairs the two. |
| N6 | `{none: PEM_UNAVAILABLE}` is SCHEMA_RECORD in the §3.1 table, A01 and A02. This is consistent with revision 14 (`995bad68`, blob `accca754`, read here only as a proposed dependency). |
| N7 | "local `main` (SD-144)". |
| N8 | §8's new paragraph: every positive trajectory runs the real migration, and every post-activation TASK_RESULT carries 2 and the typed slot. |
| N9 | A06 adds the principal, peer-implementer and later-empty-result negatives. |

## Notes

- **RN1 (codes on pre-activation and old systems).** At the base, a record with `schema` other than 1 fails the
  envelope check at `ledger/schema.py` l.657, which reports `SCHEMA_RECORD`. The repair maps "a pre-activation
  schema-2 record" and "unsupported integer versions" to `SCHEMA_UNSUPPORTED`. On `/1` to `/3` that would change a
  frozen refusal code. State that `/1` to `/3`, and any pre-m behaviour the build keeps, retain `SCHEMA_RECORD`, or
  disclose the new mapping as a `/4`-only delta. The draft's general line "`/1`–`/3` new requests ... remain
  unchanged" covers this only implicitly.
- **RN2 (in-flight work across m).** A task issued before m whose result arrives after m must resubmit at schema 2
  with the typed slot. A request signed before m but never admitted is refused as a new submission. Both are
  fail-closed, and A14 requires the slot on every new result after m. Briefs and contracts rendered before m should
  be re-rendered, or the agent told of the active schema, so this is not a silent waste loop. Name this in A01 or
  §8's fixture paragraph.
- **RN3.** No new contradiction found. §1, §4's freeze text, the 2a.3 row, the cache row and §5's "excludes
  cache-version metadata" are now mutually consistent: the H0 reconstruction is not waived. §11 correctly relabels
  the original draft's evidence as not re-executed.

## Hygiene and probes

- `cat /proc/loadavg`: 1.27 / 1.28 / 1.21 before cloning. One process at a time.
- `git diff --check e5383ffe` in the fresh clone: clean (exit 0). The only tracked change against base is the one
  draft, 776 lines.
- No test run: the repair changes only the document, and the code tree equals the base. The slice-1 baseline from
  my first check (21 tests OK) still applies to that tree.

## Required answers

1. **Material findings:** B1 is closed. B2 is closed apart from RB1, in which the post-activation schema-1 refusal
   strands the `REISSUE` resubmission and its retained never-lost record. N1 to N9 are answered. RN1 to RN3 are
   notes.
2. **Realized results or gate evidence:** none. This was a document and code read with a whitespace check; no
   tests were run and no scientific results or gate evidence were produced or reviewed. Null envelope: I examined
   the repair diff, the schema producers, validators and re-issue path in the source, and the A14, S-38 and Manual
   schema text. Unexamined: running any A01 to A12 case, the human route at run time, consumer histories, mutants,
   and the repair report's bundle.
3. **Variants:** none. I rechecked one candidate (`67d970b7`) and evaluated no alternatives.
