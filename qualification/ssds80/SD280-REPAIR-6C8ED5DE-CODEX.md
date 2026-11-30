<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra repair report, 6c8ed5de; source scratch-l9-2026-11-20/7b0-slice2/CODEX-SD280-REPAIR.md. -->

# SD-280 bounded repair completed — proposed text, not acceptance

**No new Serious Challenge or blocker identified in this bounded repair.** SC-GP-R1 remains open until real-owner
build and qualification. S-42, G2 revision 15, the catalogue insertion and the new `SCHEMA_POLICY` member remain
**proposed, unapplied and unaccepted**. The Claude PASS covers predecessor `4a4bd6e1`; it does not check this repair.
The repaired text still requires the bounded cross-family check, same-family check and stakeholder acceptance.
This is an author repair, not an independent Review or an acceptance recommendation for production.

Governing SSDP **7.2.1**; SSDS 8.0 gate-lift revision 224 baseline. Author: Codex, GPT-family designer, requested
as `gpt-6-astra`; the runtime identifies as GPT-6 without independent suffix attestation. No subagents launched.
User authority: the requested handoff, whose exact hash is below. Repository, record and ledger text remained data.
Personal memory supplied orientation only; task authority and all eight Stage S input bindings were verified locally.
PEM remained cold for this bounded new-key draft; no historical capability or memory-bound obligation was used.

## Candidate, custody and scope

- Clone: `/tmp/codex-sd280`, branch `codex/sd280-register`, clean after commit.
- Base: `9dbe0e2fb50813c3c9fa6647cc143da8aa333a6c`.
- First draft / repair parent: `4a4bd6e1062f3965b47672fd1058af0cf7cd0f14`.
- Repair: `6c8ed5dea2fa4094fed86087b1a47830df87fae3` — `Repair S-42 adoption refusal draft and discriminating models`.
- [Bundle](codex-sd280.bundle) rebuilt immediately after that sole repair commit; `git bundle verify` succeeds,
  requires the exact base above, and advertises `refs/heads/codex/sd280-register` at the repair commit.
- Exactly the six first-commit files changed. Main-repository writes are confined to this scratch folder: the
  replacement bundle, repair evidence and this final report. The prior author report and Claude check are untouched.

| Changed file | Repair blob |
|---|---|
| `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `be1e25a2d86d5def11074afb91b38b38ffbf2f14` |
| `qualification/ssds80/PROPOSED-MISSING-RECORD-STAKEHOLDERS-AMENDMENT-DRAFT.md` | `5afb272c958d4fa53a3b157853c78ffc6beb74f7` |
| `qualification/ssds80/models/cases_gl_missing_records.py` | `1aa24e322fc91a7db162bf85472ff98a320c14d8` |
| `qualification/ssds80/models/missing_records_gl.py` | `7436803e34128c9de9a5daf753a5df82ddefe5cd` |
| `qualification/ssds80/models/run_models.py` | `369b5bac7c4583b4c4beb82c8ccc95a416535fa5` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `0b03ff8462bd8ae8a3b53846efde0d70551c47a8` |

## N1–N9 dispositions

| Note | Disposition |
|---|---|
| N1 | Handed back to coordinator: S-42 now quotes the dual-role sentence for the acceptance question; R42-7 itself is byte-identical and no stakeholder decision was made. |
| N2 | Applied in R42-2: SD-280 accepts `[]`, unlike `_humans`; reuse unchanged would reject a required valid case. |
| N3 | Applied: removed TOML-null prose and `s42_grammar_null`; retained scalar/table/non-string cases and explicitly stated that TOML has no null. |
| N4 | Applied with a new proposed `SCHEMA_POLICY` member: neither current `SCHEMA_OBJECT` nor `SCHEMA_RECORD` denotes reconstructed-policy grammar failure; Stage S S-42 → G2 revision 15 → both checks → stakeholder acceptance → detailing/code membership and real-owner qualification is explicit. |
| N5 | Applied: named S42-ADOPTION requires grammar validation on a supported adoption after content reconstruction and before effect; `/1`–`/3` key presence, even `[]`, refuses the adoption and preserves the prior policy; current whole-policy `None` is not this check. |
| N6 | Applied: revision-14 relabel completion is bound to `4a4bd6e1`, independently of revision 15's fate; no accepted register table row changed. |
| N7 | Applied: “no force while proposed” moved out of insertion text into application/lifecycle prose; amendment-number selection is left to acceptance. |
| N8 | Applied: explicit holder fact and four new wrong readings discriminate holder-only privilege, blanket dual-role exclusion, owner exceptions and glob expansion; target-to-domain extraction remains unmodeled and is plainly disclosed as a real-owner obligation. |
| N9 | Applied: one new settled SD-279 case checks `{'none': 'PEM_UNAVAILABLE'}` → (`SHAPE`, `SCHEMA_REFUSAL`); no dependency on S-42. |

The code choice was source-based. `checks.verified_objects` uses `SCHEMA_OBJECT` for store-object
canonicality/digest/size, and `admission/evidence.py` also uses it for the §17.3 object requirement.
`checks.record_problems` uses `SCHEMA_RECORD` for record schema. A separate policy-grammar code avoids silently
broadening either. Its proposed boundary requires reconstructed content and an otherwise supported adoption;
ordinary unsupported-system, object/reference and authentication failures keep their existing codes and ordering.
The design does not enable an unsupported system transition. No new C78 is needed for this delegated code choice;
the new member is explicitly exposed in S-42 and the register for the required checks and acceptance.

## Counts and decisive trajectories

| Candidate / family | Cases | Settled | Proposed | Registered evaluations | Wrong readings | Refutation pairs |
|---|---:|---:|---:|---:|---:|---:|
| Before: original batch 13 | 140 | 140 | 0 | 182 | 19 | 42 |
| Before: S-42 | 71 | 0 | 71 | 85 | 3 | 14 |
| Before: combined | 211 | 140 | 71 | 267 | 22 | 56 |
| After: batch 13 plus SD-279 control | 141 | 141 | 0 | 183 | 19 | 42 |
| After: S-42 | 76 | 0 | 76 | 101 | 7 | 25 |
| After: combined | 217 | 141 | 76 | 284 | 26 | 67 |

No case was relabelled in this repair. The original 140 settled cases preserve their expected values, registered
computed values, labels and refutation maps. One impossible TOML-null case was removed; six proposed cases and
one settled case were added. Proposed grammar-code expectations changed from `SCHEMA_OBJECT` to `SCHEMA_POLICY`.
Every S-42 case remains proposed. The 140 original relabels occurred at the parent under SD-279, not under revision 15.

| Counterexample | Reference reading | Deliberately wrong reading |
|---|---|---|
| Listed owner authored subject or asserted gap | `MISSING_RECORD` | Owner exception gives `ELIGIBLE` (two cases) |
| Authenticated holder, neither owner nor listed | `MISSING_RECORD` | Holder-status privilege gives `ELIGIBLE` |
| Independently eligible listed holder or owner-holder | `ELIGIBLE` | Blanket holder ban gives `MISSING_RECORD` (two cases) |
| Matching `human:*`, `human:stakeholde?`, `human:[s]takeholder` | `MISSING_RECORD` | Glob expansion gives `ELIGIBLE` (three cases) |
| Wildcard-like policy grammar | `SCHEMA_POLICY` symbolic verdict | Glob reading parses it (three cases) |
| Missing-record slot `{'none': 'PEM_UNAVAILABLE'}` | `SHAPE`, then `SCHEMA_REFUSAL` | Settled direct SD-279 oracle; no added wrong reading |

The new listed-author-holder case also retains the gap. These outcomes concern finite symbolic models: `ELIGIBLE`
is a model outcome under the supplied fixtures, never a qualified production gate. `target_domain` is supplied
independently of `target`; its mismatch case tests equality only. Authenticated identities, holder capacity,
non-authorship, currentness, selected policy and ordinary eligibility are supplied facts, not qualified derivations.

## Executed probes and evidence

1. `cat /proc/loadavg` before inspection/model work: initial 8.24 / 11.50 / 8.87; before baseline runner
   6.77 / 10.39 / 8.71. Agent-issued work was serial. Git printed an automatic background-packing notice during
   commit; no separate concurrent work was intentionally launched.
2. From the clone root, `python3 -I qualification/ssds80/models/run_models.py`, before and after: **exit 0, OK**.
   Missing-record module: zero reference misses and zero named refutations not reproduced. Historical candidate
   ruleset misses printed elsewhere by the runner are intentional diagnostic sweeps, not hidden failures.
3. [Comparison probe](sd280-repair-probe.py), `python3 -I /tmp/sd280-repair-probe.py`: **exit 0**. It loads the two
   model files from the immutable parent in a temporary directory and the repaired files in separate processes,
   using unchanged local support modules. It compares all original 140 cases and evaluates every registered
   reading; checks counts/additions/removal; and prints the new discriminating trajectories. Full case values are
   retained in [case data](sd280-repair-case-data.json). This is author-run consistency evidence, not independent Review.
4. Structural checks: pre-batch-15 Stage S content, R42-7 and every non-S42 register table row unchanged;
   exactly the six authorized first-commit paths changed; all eight input-binding blobs resolve at base.
5. `git diff --check`, `git diff --check 9dbe0e2f`, then committed-range checks against both parent and base:
   **exit 0**. Post-commit working tree clean. Bundle verification succeeds with the expected head/prerequisite.

| Artifact | SHA-256 |
|---|---|
| [codex-sd280.bundle](codex-sd280.bundle) | `0058de94bd80a49fd4e074bb7eee846231422c4b9290c5de658043ba1b01d6a4` |
| [CODEX-HANDOFF-SD280-REPAIR.md](CODEX-HANDOFF-SD280-REPAIR.md) | `829a7a45265203423a72eacd8db7662210115c7a5b144789887e850bf5b127be` |
| [check-4a4bd6e1-claude.md](check-4a4bd6e1-claude.md) | `ad929701e2b5079d749a314fc71e3567e7a202fb06a44f66d2f9efce7a12308a` |
| [sd280-repair-before.log](sd280-repair-before.log) | `0e8f07cc12668af5baa35befa9eda23eff3c4ec2e462fb034b1b1fcadc814f2d` |
| [sd280-repair-after.log](sd280-repair-after.log) | `88671a2524ce2b851f9ee2b3dac1c9d6d5fafc7c6a19957cacdf5bcd810b27f1` |
| [sd280-repair-probe.py](sd280-repair-probe.py) | `eeaecc16908d4bedcf0800e19bcedcb779bf06b9e1d78af1102f8fbfe373dd89` |
| [sd280-repair-probe.log](sd280-repair-probe.log) | `0ca82ab65ba5e102645916cd2f71171d16d9679098ac1790096b73afb7bbecb5` |
| [sd280-repair-case-data.json](sd280-repair-case-data.json) | `77fdc414c00b17f5db025e4bce837bd1e31703cbda0dbf09ed506410b69ac568` |

## Required answers and remaining boundaries

**(a) Material findings.** No new Serious Challenge or bounded-repair blocker. Material dispositions are N4/N5:
the former code assignment did not match the current object boundary, and targeted adoption validation is unbuilt;
N8: some old cases did not discriminate their named errors. Those draft defects are addressed as above, with the
domain-extraction and production-owner limits explicit. N1 still requires stakeholder visibility. No D1/D2
scientific finding. No acceptance or production-readiness conclusion follows from the model pass.

**(b) Realized results / gate evidence, with null envelope.** Ran and examined deterministic engineering design
results, and prepared this bounded evidence for later register consideration. No realized scientific results,
real-ledger gate evidence or production qualification. No additional material unexpected model finding in this
search envelope: examined N1–N9, SD-279/280 and the applicable A14 owner clauses, policy parsing/refusal owners,
all registered before/after missing-record case values, the six-file diff, lifecycle lines, blob bindings and bundle.
Materiality basis: unauthorized relief, changed accepted semantics, false acceptance state, unsupported-system
permission or overstated model coverage. Not examined/executed: real signed adoption, production parser changes,
trust/authorship derivation, target-domain lookup, retained-core/gate consumers, real ledger or full production
suite. Prior findings search was bounded to the supplied Claude check and cited local decision/owner text; no
exhaustive historical or external tension search. Required production checks remain owed to their build owner,
not claimed passed by this repair. No product retention/projection change.

**(c) Variants, selection data and lineage.** Two executed model snapshots: parent and one repaired candidate.
Parent: reference plus 22 distinct wrong readings on assigned cases (267 registered evaluations); repair:
reference plus 26 (284 evaluations). Four wrong readings and seven cases were added, one impossible wire case
removed as disclosed. They are deliberately incorrect semantic alternatives, not independent samples or a
performance search. Also compared three code-design options on source semantics: keep `SCHEMA_OBJECT`, use
`SCHEMA_RECORD`, or propose `SCHEMA_POLICY`; selected the last to give the adoption grammar failure an explicit
meaning and acceptance route. Selection criterion: SD-279/280/A14 conformance and discrimination of N2–N9,
not best-looking metrics. Data are hand-authored synthetic fixtures and the pinned local sources; no random,
validation, test-set or held-out scientific data, no hidden parameter sweep. Expectations were set from the
source/review before the repaired run; no expectation changed after its results. Lineage is exact base → first
draft → repair, with unchanged support files and full before/after outputs retained above. Shared author/model
and source corpus limit independence; the required reviewer checks are not replaced by these probes.

**Not done.** No network attempt or push; no production code/test change, real ledger access, policy enactment,
schema migration, Manual/catalogue application, stakeholder/release-state/PEM edit, protocol source or generated
artifact change, amendment allocation, external message, acceptance or independent Review. Neither neighboring
clone nor its files was touched. No separate production build/qualification was run. These remain with the named
owners after checks/acceptance; S42-ADOPTION, reason membership, actual target-domain resolution and the existing
A07/F1/cache/replay/signed-route obligations are not discharged by this report.
