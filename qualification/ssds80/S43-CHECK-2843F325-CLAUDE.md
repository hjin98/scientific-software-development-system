<!-- Record, verbatim apart from stripped trailing whitespace: Claude cross-family check of 2843f325; source scratch-l9-2026-11-20/7b0-slice2/check-2843f325-claude.md. -->

# Check of 2843f325 (S-43: schema-2 gate reason codes, G2 revision 16 proposed)

**Verdict: NO-PASS.**
- **B1 (text):** S-43 shows `SCHEMA_POLICY`'s `/1`-`/3` branch as live. On the current sources that branch can never emit the code, and the text does not tell the stakeholder.
- **B2 (model):** the reference model gets a benign-class conflict wrong, and no case catches it.

Both repairs are small. There is no SERIOUS CHALLENGE and nothing beyond B1 and B2 blocks. The four gate codes, the non-merit treatment, the history stability, the lifecycle lines and the schema-2 reservation itself are sound.

Governing SSDP 7.2.1. Reviewer: Claude (Claude-family), doing a bounded cross-family check of Codex Astra's GPT-family draft. I used the Independent Review stance: authority reconstructed from base `ccb4be30`, and all repository and report text treated as data. No agents were launched. This check accepts nothing.

Subject:
- Clone `/tmp/codex-s43`, branch `codex/s43-codes`.
- Commit `2843f325147525ee27c5630d66ae35a9e9c22529`, base `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`.
- Six files changed, matching the handoff's scope; no `orchestrator/` change.

## Authority reconstructed

- **Slice 2 detailing §6** (blob `a35690a1`; the four starred members and their rows):
  - `REF_GATE_SHOWING`: step 2, for ACCEPT, when the material A14 projection changed between showing and held head. Never `OBLIGATION_PREDICATE_UNMET`.
  - `OBLIGATION_GATE_EVIDENCE`, `_MISSING_RECORDS` and `_COVERAGE`: step 7, for an unqualified ACCEPT (U below), as three separate terms. They are kept out of `MERIT_CODES`, all distinct failures at a reached step are reported, and no schema-1 refusal is rewritten.
  - §6's closing paragraph asks for a reviewed register supplement before D4 installs them.
- **Manual §16.6 and catalogue §16.6 (A14).** For U: refuse when required evidence is unavailable, disputed or stale, or when an unresolved applicable root is `MATERIAL_UNCERTAINTY` or `BLOCKER`. A conflict keeps the original excluding class, other unresolved conflicts require unknown coverage, and unknown or incomplete coverage (unresolved carry included) is a separate refusal. QUALIFIED is capped at P, and REJECT is not subject to these exclusions.
- **Catalogue §8.4.** Families `SCHEMA_*`, `REF_*`, `OBLIGATION_*` and others. "[delegated] The exact member list of each `*` family, which is closed per schema version."
- **SD-281 (item 149).** "`/1`-`/3` refuse the key, even empty, refusing the adoption and keeping the prior policy; the proposed refusal code `SCHEMA_POLICY`." Also: "`SCHEMA_POLICY` must be placed in a closed schema-version reason vocabulary (Manual §3.6, §27.2; catalogue §8.4) when it is built."
- **Code at base** (read only; it shows implementation boundaries, not authority):
  - `admission/checks.py`: `REASONS` (the schema-1 docstring), `MERIT_CODES`, and `on_merits`, where every reason must be a merit code.
  - `admission/engine.py`: a `/4` GATE_DECISION ACCEPT is refused today (the positive stop); a lifecycle `RULESET_ADOPTION` falls through to "not admitted until Phase F step 7g"; lifecycle refusals are `EntryInvalid` set-asides.
  - `derivation/history.py` `_system_problem`: a ruleset "cannot change to or from" a joint-fixture system, and `JOINT_FIXTURE_SYSTEMS = {ssds-rules/3, ssds-rules/4}`.
  - The detailing: schema 2 is activated only on `/4` ("`/1`-`/3` retain that code and their existing grammar").

## Question (1): the four gate codes

| Code | Finding |
|---|---|
| `REF_GATE_SHOWING` (R43-1) | Matches §6: step 2, ACCEPT (both Q and U), after a valid named-head reconstruction. Failed reconstruction, fabricated rows and false provenance stay `REF_OBJECT`; a missing target stays `REF_TARGET`; REJECT gets no new freshness check. Unrelated appends and same-prefix inputs are negative controls. This matches catalogue §16.6 ("A stale retained showing is not silently updated ... regenerate/show ... fresh decision"). It is not `OBLIGATION_PREDICATE_UNMET`. |
| `OBLIGATION_GATE_EVIDENCE` (R43-2) | Matches §16.6's required-evidence term: step 7, U only. It stays distinct from step-2 `BASIS_MINIMUM` and step-6 `STALE_BASIS`, and an earlier failure suppresses it. No current code already owns this U check, since today the `/4` positive gate stops before it, so nothing existing is re-meant. |
| `OBLIGATION_GATE_MISSING_RECORDS` (R43-3) | Matches §16.6's exact two-class term over effective classes of unresolved applicable roots. A conflict keeps the original excluding class, reclassification is per root, and an unscreened carry, the three benign classes, Q and REJECT are negative controls. It is not merged with coverage. |
| `OBLIGATION_GATE_COVERAGE` (R43-4) | The text matches §16.6 and SD-261: unknown or incomplete enumeration, uncovered sources, unresolved carry, and "other unresolved conflicts". A blocker alone gives only the class code. **The model contradicts the "other unresolved conflicts" part (B2).** |

- **Non-merit.** R43-7 keeps all five codes out of `MERIT_CODES` and the merit prefixes. The mixed-merit cases preserve F35's all-reasons rule (`on_merits` at base agrees).
- **Distinct from neighbouring codes.** Each is distinct from `OBLIGATION_PREDICATE_UNMET` (claimed discharge), `STALE_BASIS`, `BASIS_MINIMUM`, `SCHEMA_RECORD` (closed record shape) and `CONFORMANCE_RESULT`. An unanswered slot stays result-only `CONFORMANCE_RESULT`, a malformed slot stays `SCHEMA_RECORD`, and a typed empty slot answers only its slot.
- **Schema-1 refusals never rewritten.** R43-8 preserves bytes, reason, identity, receipt and position reading; the REISSUE exception does not convert anything.

## Question (2): `SCHEMA_POLICY` in schema 2

**The reservation fits the authority.** Reserving the member in schema 2 now, before schema 2's vocabulary freezes, satisfies SD-281's "closed schema-version reason vocabulary". Catalogue §8.4 makes `SCHEMA_*` membership closed per schema version, and member lists are delegated. Manual §3.6 and §27.2 make later additions a new schema version, so reserving now is the economical choice. A never-emitted reserved member has precedent: `CYCLE_WARRANT` "is not emitted until Stage S defines it".

**It grants no force early.** Emission waits for the built and qualified lifecycle owner. Before that, the existing unsupported or unbuilt behaviour holds, and schema 1 receives nothing. The carrier is the refusal diagnostic for the submitted adoption, never an admitted record, which answers my earlier RN1. The model's `policy_before_owner` wrong reading is refuted.

**B1: the `/1`-`/3` branch can never emit the code.**
- Schema 2 exists only on `/4`.
- `history._system_problem` refuses any ruleset change to or from `/3` or `/4`, so a schema-2 ledger can only select `/4` grammar.
- On `/1`-`/3`, schema 1 is in force, and R43-6 and the amendment draft say schema 1 "cannot emit the new member".

The consequence: SD-281's `/1`-`/3` refusal survives (no adoption admitted, prior policy kept), but never with `SCHEMA_POLICY`. Under current sources, `SCHEMA_POLICY`'s only reachable trigger is bad `/4` grammar. That narrows SD-281's recorded "/1-/3 ... the proposed refusal code `SCHEMA_POLICY`". R43-5 and the second register row still present the `/1`-`/3` key-presence branch as a live `SCHEMA_POLICY` trigger ("key presence (even `[]`) in the selected `/1`–`/3` grammar, fails here"), and nothing puts the narrowing to the stakeholder.

## Question (3): revision 16's lifecycle lines

Revision 16 binds only after both checks and the stakeholder's acceptance, as stated in:
- the front matter (`status: proposed revision 16 over accepted base through revision 15`);
- STATUS;
- REVISION 16;
- the §4.2 header;
- "Lifecycle and hand-back".

No accepted row changed: the register diff removes no `|` line, revision 14's and 15's tables are untouched, and the Stage S diff removes no line. The only edit to accepted text is the `revision:` field's stale "15 (S-42; proposed ...)", corrected to "accepted by SD-281, record item 149; no build". That is a lifecycle fix and agrees with SD-281.

## Question (4): the catalogue §8.4 draft

**Not needed.** §8.4 already delegates each family's exact member list, and all five codes belong to existing families (`REF_*`, `OBLIGATION_*`, `SCHEMA_*`).

**Correct, but not minimal.** It restates each member's meaning, boundary and controls almost in full. That makes it a second detailed home beside S-43, against the one-owner rule. It is correctly marked unaccepted and unapplied, with no A-number. See N1.

## Question (5): do the cases discriminate?

All 16 named wrong readings are refuted on their designated cases. I confirmed this from the runner output and by direct evaluation. Each wrong reading the handoff required is present:

| Required wrong reading | Model's name |
|---|---|
| Gate wait coded as a merit refusal | `gate_wait_is_merit` |
| Showing drift coded `OBLIGATION_PREDICATE_UNMET` | `drift_is_predicate` |
| Missing-class and coverage merged | `merge_missing_coverage` |
| Schema-1 refusal rewritten | `rewrite_schema1` |
| `SCHEMA_POLICY` raised before its owner exists | `policy_before_owner` |

Others are also present: `latest_head`, `all_classes`, `empty_means_complete`, `first_exclusion_only`, `exclude_qualified`, `defer_policy`, `extend_schema1`, `policy_is_record`, `admit_then_parse`, `unanswered_is_schema` and `ignore_showing`.

**B2: one reference result is wrong.** I evaluated these inputs myself in `$TMPDIR`:
- `gate(Gate(roots=(Root('r1', state='CONFLICT', effective_class='NON_MATERIAL_LIMITATION'),)))` returns `()`. A direct, unresolved, benign-class conflict yields no coverage code, which contradicts R43-4 and §16.6 ("other unresolved conflicts require unknown coverage").
- The `benign-conflict` case passes only because it injects the string `'benign-conflict'` into `coverage_causes`. The model never derives it from a conflicting root, so the case is vacuous for the root-state reading R43-4 names as a positive control.
- For contrast, the same root with an excluding class, plus an unknown-coverage cause, correctly gives both codes.

## Runs

1. `cat /proc/loadavg`: 8.75 / 9.82 / 12.39.
2. `cd /tmp/codex-s43 && python3 -I qualification/ssds80/models/run_models.py`: **exit 0**, final line `OK`.
   - `cases_gl_gate_codes`: 68 cases, all proposed, 0 misses, 0 unreproduced refutations.
   - `cases_gl_missing_records`: 217 cases, all settled, 0 misses.
   - The runner's historical-ruleset diagnostic misses are its usual sweeps.
3. `git -C /tmp/codex-s43 diff --check ccb4be30..HEAD`: clean (exit 0).
4. Direct evaluation of archived copies of the model in `$TMPDIR`. Besides the B2 inputs above:
   - drift plus a missing minimum returns only `REF_GATE_SHOWING` (see N3);
   - a schema-1 adoption with a built owner returns the model-only status `SCHEMA1_NO_NEW_CODE` (the basis for B1);
   - the module totals 68 cases, 110 evaluations and 16 refuting readings.

No tracked file in the clone was changed. The runner wrote only into the git-ignored `__pycache__`.

## Blockers

**B1.**
- **Locator:**
  - Stage S batch 16, R43-5 (the "/1–/3 grammar ... fails here" sentence) and R43-6;
  - G2 revision 16's second row;
  - the amendment draft's `SCHEMA_POLICY` row.
- **Authority:**
  - SD-281's recorded concrete form ("/1-/3 refuse the key ... the proposed refusal code `SCHEMA_POLICY`");
  - the detailing (schema 2 only on `/4`);
  - `history._system_problem` (no ruleset change to or from `/3` or `/4`);
  - AGENTS.md's Lossless Representation rule (current decisions and material uncertainty must be prominent).
- **Defect:** S-43 presents an unreachable trigger as live, and narrows an accepted stakeholder statement without saying so.
- **Minimal repair:**
  - Add one paragraph to R43-5/R43-6, echoed in the row and the acceptance hand-back. It should say that under current sources a schema-2 ledger can only select `/4` grammar, so `SCHEMA_POLICY`'s emitted reach is bad `/4` grammar. On `/1`-`/3` (schema 1), SD-281's key refusal still refuses the adoption and keeps the prior policy, through the existing unsupported or unbuilt boundary or a future schema-1 fail-closed diagnostic, never through `SCHEMA_POLICY`.
  - Put this to the stakeholder as a narrowing of SD-281's recorded code binding to accept, or to direct otherwise.
  - Optionally rename the model case to state this.

**B2.**
- **Locator:** `qualification/ssds80/models/gate_codes_gl.py` `gate()`, the computation of `causes`; `cases_gl_gate_codes.py`, the `benign-conflict` case.
- **Authority:** R43-4 itself; catalogue and Manual §16.6 ("other unresolved conflicts require unknown coverage").
- **Defect:** the reference model omits a coverage cause that the accepted rule requires, and the only case covering it is vacuous.
- **Minimal repair:**
  - Add a DIRECT `CONFLICT` root whose class is not excluding to the coverage causes.
  - Replace or add the case with `Root('r1', state='CONFLICT', effective_class=<benign>)`, expecting `OBLIGATION_GATE_COVERAGE` and no missing-record code.
  - Add a wrong reading that ignores root conflicts, so the case discriminates.

## Notes (non-blocking)

- **N1 (the amendment).** Either drop the §8.4 draft, because member lists are delegated, or reduce it to the five names with one-line families and steps and a pointer to S-43, to avoid a second detailed home.
- **N2 (stale lifecycle text left at base).**
  - The workplan's revision 15 `revision_status` and the §8 revision-15 entry still say "the 76 S-42 case relabels owed". Base `3db2ebca` settled them, and the runner shows all 217 cases settled.
  - The Stage S front matter still calls batch 15 "proposed" and has no batch-16 line.

  S-43 disclaims these lines ("older proposal-era sentences above do not undo ...") instead of reconciling them. All are within the files it may change.
- **N3 (model).** Only step 7 models multiple simultaneous failures. A step-2 drift plus a missing minimum returns only `REF_GATE_SHOWING`. Detailing §6's "report each distinct code" rule speaks of §16.6 exclusions at a reached step, so this is acceptable, but say that step-2 multi-reporting is unmodelled.
- **N4 (model).** `rewrite_schema1` discriminates trivially: identity against a byte replacement. Real retained-refusal replay remains a real-owner obligation, as the text says.

## Not examined

- The author's scratch report, beyond the cited sections; the bundle and the author's logs.
- Production behaviour of any new code. Nothing is built.
- The other slice-2a blockers (B2 to B5 of the build report).
- The slice 2 detailing beyond §6, §7's intro, and the schema-2 activation lines.
- Revision 14's and 15's rows themselves, beyond confirming they did not change.
- Other model modules, beyond the runner's exit status.
- Network or native issue sources.

## Required answers

- **(a) Material findings.**
  - B1: `SCHEMA_POLICY`'s `/1`-`/3` trigger is unreachable on current sources, and that undisclosed narrowing of SD-281 needs a stakeholder-visible statement.
  - B2: the reference model's benign-conflict coverage is wrong, and its case is vacuous.
  - N1 and N2 are representation issues.
  - There is no Serious Challenge and no scientific (D1/D2) finding. I launched no agents.
- **(b) Realized results and gate evidence.** I ran deterministic design-model runs and direct model evaluations in `$TMPDIR`. These are engineering review evidence, not scientific results or production gate evidence.
  - Examined: all 68 S-43 cases and their readings; the S-43 text, the register rows, the lifecycle edits and the §8.4 draft. I checked them against detailing §6, Manual and catalogue §16.6, catalogue §8.4, SD-281, `checks.py`, the `engine.py` lifecycle and positive-stop paths, and `history._system_problem`.
  - Not examined: the items listed above.
  - Materiality basis: anything that could make a gate wait end a candidate, merge distinct exclusions, rewrite history, grant `SCHEMA_POLICY` force early, or misstate an accepted decision.
- **(c) Variants.** I selected none. I evaluated the authored reference reading and its 16 named wrong readings as written, plus three ad-hoc probe inputs to the reference functions (the benign conflict, drift plus minimum, and a schema-1 adoption) to test R43-4, R43-7 and R43-6. Data: synthetic fixtures only, with no held-out data.
