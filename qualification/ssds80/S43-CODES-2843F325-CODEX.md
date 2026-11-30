<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra S-43 and G2 workplan revision 16 draft report (codex/s43-codes 2843f325); source scratch-l9-2026-11-20/7b0-slice2/CODEX-S43-CODES.md. -->

# S-43 schema-2 gate codes — completed author draft

**Proposed, not accepted or built.** Commit `2843f325147525ee27c5630d66ae35a9e9c22529` supplies Stage S batch 16 (S-43),
proposed G2 revision 16, a separate unapplied catalogue §8.4 amendment draft, and registered design models.
The proposal places all five codes in schema 2 now, reserving `SCHEMA_POLICY` for emission only after its
lifecycle adoption owner exists and is qualified. No new Serious Challenge was established. SC-GP-R1 and
all separate slice-2a build/qualification blockers remain open. Two independent checks and stakeholder
acceptance are still required; this author run supplies neither check nor acceptance.

## Custody

- Governing SSDP **7.2.1**; recorded public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`.
- Designer: Codex, GPT family; requested `gpt-6-astra`. Runtime identifies as GPT-6 without an independently
  verifiable suffix. No subagent or reviewer was launched; no family-independence claim.
- Isolated local clone `/tmp/codex-s43`, branch `codex/s43-codes`; base
  `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621` from local `claude/round-226`.
- One commit: `2843f325147525ee27c5630d66ae35a9e9c22529` — Draft S-43 schema-2 gate codes and proposed G2 revision 16.
- Final tree `ef1cffa372ff94d6d3d8328f2e3361c2634e973f`; clone worktree clean. Six changed files, all within the authorized allowlist.
- Bundle [codex-s43.bundle](codex-s43.bundle), created immediately after the commit; verified successfully.
  Required base `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`; contained branch `refs/heads/codex/s43-codes`.
  SHA-256 `5773fd37e81c6d827c0afa30a7b381d6eb72942b8526d1afaefbca69c179a9b5`.
- No push or network attempt. `/proc/loadavg` was checked before clone/model work: `12.64 13.23 15.54`.
  Foreground commands and model runs were serial. Git itself announced automatic background packing at
  commit time; no agent parallel worker was started, and no matching Git packing process remained at verification.
- Main-repository writes are confined to this scratch folder (bundle, this report, evidence).
  `/tmp/codex-7b0-s2a` was not accessed or changed.

## Committed blobs

All paths below resolve at the final commit in the isolated clone or supplied bundle.

| Path | Git blob |
|---|---|
| `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `f2d9f23a9df8d4f91ef21bd36ab89f30b12b890c` |
| `qualification/ssds80/PROPOSED-SCHEMA2-GATE-CODES-AMENDMENT-DRAFT.md` | `fd383a3aabf3244cb246582ef80286d59ce97611` |
| `qualification/ssds80/models/cases_gl_gate_codes.py` | `40f577d6d64084f03f1bc895cddfac40434ae682` |
| `qualification/ssds80/models/gate_codes_gl.py` | `fdcd93f9d6e0304d8762f1de4d973401d8f444ba` |
| `qualification/ssds80/models/run_models.py` | `8e5f76103f62145e5249f814b7c2d51249518b85` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `3d184731a69f072be19b2662c7af45ac48aca5b4` |

## Readings and questions, one line each

- **R43-1:** `REF_GATE_SHOWING`, ordinary step 2 for Q/U material projection drift after valid original reconstruction; unrelated append is a control; re-show/re-sign.
- **R43-2:** `OBLIGATION_GATE_EVIDENCE`, reached step 7 for U's unavailable/disputed/stale required evidence; preserve earlier `STALE_BASIS`/`BASIS_MINIMUM` distinctions.
- **R43-3:** `OBLIGATION_GATE_MISSING_RECORDS`, reached step 7 for U's unresolved applicable effective `MATERIAL_UNCERTAINTY`/`BLOCKER`, with exact roots and conflict/reclassification semantics.
- **R43-4:** `OBLIGATION_GATE_COVERAGE`, reached step 7 for U's unknown/incomplete coverage, uncovered sources, unresolved carry or other conflicts; independent of missing class.
- **R43-5:** `SCHEMA_POLICY`, lifecycle S42-ADOPTION target-grammar validation after reconstruction and before effect; future refusal diagnostic tied to submitted identity, never an admitted adoption record.
- **R43-6:** all five explicit members belong to schema 2 now; membership does not activate producers/adoption, extend schema 1 or enable unsupported transitions.
- **R43-7:** all five are non-merit and never end candidates, including mixed-merit refusals; preserve distinct simultaneous exclusions and neighboring result/schema/discharge meanings.
- **R43-8:** historical schema-1 bytes, reasons, identities, receipts and position-specific readings remain unchanged; new showing is a new signed submission, never retrospective admission revision.
- **Questions:** none newly required; no C78 or A-number allocated. The commissioned membership choice remains proposed for the required checks and stakeholder decision.

The lifecycle step is deliberately identified by its actual owner, not falsely assigned ordinary Admission
step 7: Phase F milestone 7g and ordinary Admission step 7 are different. Current `EntryInvalid` output is
plain and emits no coded refusal. The unbuilt owner still owes concrete diagnostic transport/retention,
supported-operation guards and prior-policy preservation. If its carrier needs new schema fields/kinds,
it returns to that owner; this draft grants none.

## Cases and probes

- **68 cases, all proposed; 110 evaluations; 16 wrong readings; 42 refutation pairs.** Zero reference misses,
  zero undiscriminated named pairs, unique case names. Existing cases/labels are unchanged, including the
  already-settled S-42 cases at this base. No replacement of the 217-case missing-record model.
- Required command, from clone root: `python3 -I qualification/ssds80/models/run_models.py`.
  Baseline and final runs both exit **0**, final `OK`; the final output with the new S-43 module line removed
  is byte-for-byte identical by lines to the baseline output. Historical diagnostic misses in older readings
  remain intentional refutations, not reference failures.
- Discriminators cover all five non-merit singleton/mixed controls, showing drift versus unrelated append,
  old-showing → fresh-showing → U exclusion, the five classes, reclassified carry, original-class conflict,
  second unscreened carry, all three exclusions together, readable unanswered versus malformed result,
  existing discharge predicate, historical refusal bytes/receipt and unbuilt/built/schema/local policy checks.
- Python AST parsing, all case reference/refutation evaluations, allowlist equality and `git diff --check`
  pass. No inherited model file changed except runner registration. No production import in the new model.
- Author Challenge Pass: reserved-but-unbuilt code, empty-inventory bypass, class/coverage conflation,
  head-inequality overreach and a new gap retroactively recoding old refusal were considered explicitly.
  The draft preserves the owners and tests the bounded symbolic distinctions; no accepted-parent contradiction
  was established. This is self-check evidence, not an independent Review.

Wrong-reading configurations: `admit_then_parse`, `all_classes`, `defer_policy`, `drift_is_predicate`, `empty_means_complete`, `exclude_qualified`, `extend_schema1`, `first_exclusion_only`, `gate_wait_is_merit`, `ignore_showing`, `latest_head`, `merge_missing_coverage`, `policy_before_owner`, `policy_is_record`, `rewrite_schema1`, `unanswered_is_schema`.

| Receipt | SHA-256 |
|---|---|
| `codex-s43-evidence/s43-models-baseline.log` | `4528fee6b833c987dcfa236e491f7b34528ddf9f74fd9f8703e25e3f7371c377` |
| `codex-s43-evidence/s43-models-final.log` | `6ae3dd6efc6c54eb62244d4d9eb210c077dc298c72429ce60ebba1b8dacf391b` |
| `codex-s43-evidence/s43-probes.json` | `30618d6c8e0028784cdda89d10d9a98b7f12b020f49fc5ad20de8f0db2e3b3bd` |

## Input provenance

Canonical input blobs and exact locators are recorded in Stage S batch 16. The untracked inputs read in the
original scratch folder have these hashes at delivery:

| Input | SHA-256 |
|---|---|
| `CODEX-HANDOFF-S43-CODES.md` | `3c8563bc9f377f3d00b7bfb66f6f552e5d10be1a526d1be30c7bd5c3987f531b` |
| `CODEX-7B0-SLICE2A-BUILD.md` | `2e578bdf07ee247f50e4778727b8dae7de5407654e6b6673c3561678fa7190da` |
| `PENDING-FOR-SD280-BUILD.md` | `a70aebce6a6e3b7d29e6d9c84366e322b3d848e89eaab8d97ac66c4fe8c26708` |

SD-281 in the bound stakeholder record accepts revision 15; proposal-era residue was not treated as a new
unanswered decision. Revision 16's metadata preserves that acceptance and corrects the contradictory short
revision-15 label. No older Stage S prose or existing case labels were rewritten. Personal memory supplied
orientation only; current task identities and semantics were independently rebound. Project PEM stayed cold.

## Three required answers

1. **Material findings:** the missing exact-code disposition and `SCHEMA_POLICY` vocabulary/carrier ambiguity
   are addressed by the proposed rows, with acceptance still owed. A schema member cannot fabricate an adoption
   owner or a refusal receipt; a gate wait cannot end a candidate. No new Serious Challenge or empirical
   scientific result was established. Other partial-build defects were neither repaired nor declared closed.
2. **Realized results / gate evidence and null envelope:** archived finite design-model logs, literal cases,
   scope/hash probes, committed prose/model source and a verified bundle are design-review support evidence.
   There is no scientific result, live ledger, signed production refusal, real-owner gate qualification or
   stakeholder decision. The inquiry covered the five-code contract and the named owner passages/controls;
   it did not search scientific data, all ledgers, all external records or execute actual adoption, source
   closure, signatures, cache/replay or candidate-ending consumers. No global absence, completeness, production
   safety or statistical reliability conclusion follows from zero model misses. Model inputs supply grammar
   validity, authority/currentness, coverage and owner-built facts; symbolic verdicts do not derive them.
3. **Variants (count, kind, selection, data, lineage):** exactly **17 semantic configurations**, one proposed
   reference reading plus 16 authored wrong readings, exercised selectively in 68 deterministic synthetic
   cases/110 evaluations with 42 designated refutations. They were selected to distinguish D §6/§7,
   S-42/RN1/CN1 and F35 boundary confusions, not optimized on scientific data. No random seed, parameter fit,
   held-out data, production mutation or independent oracle. One newly written model/case version was run
   through the full runner; drafting corrections before its first execution were not separately evaluated
   variants. Lineage: bound local base → owner-derived draft/model/cases → full runner → author scope/probe
   check → frozen commit/bundle. Expectations preceded model execution. Model and expected cases share an
   author/source corpus; independent Claude and GPT checks remain necessary for common-mode errors.

## What was not done; required hand-back

No production code/tests, Manual/catalogue application, other plans/detailing, stakeholder record, PEM,
release state, protocol source/distributions, policy edits or real ledger changed. No migration/adoption,
ACCEPT enablement, gate lifting, build resumption, review delegation, acceptance, G3/G4 or push occurred.
Protocol package/Core qualification was not triggered by this documents-and-models-only delta; model success
is not substituted for those owners or for production tests.

Next owner sequence: bounded Claude-family check → independent GPT-family check → stakeholder acceptance of
checked revision 16 and companion wording → reviewed schema-2 freeze bound by the build owner. Real-owner
qualification remains blocking for its own closure: D §7 A01/A02/A08–A12, G04/G06/G10/G18, singleton/mixed
non-merit consumers, schema-1 historical refusal/retry/REISSUE and F1/frozen-system controls. The later
S42-ADOPTION owner separately implements/qualifies target grammar, diagnostic transport/retention,
authorization, unchanged prior policy and warm/cold/historical behavior. No code vocabulary decision alone
closes SC-GP-R1, qualifies the unfinished slice 2a, or permits proceeding to 2b.
