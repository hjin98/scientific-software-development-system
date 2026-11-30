<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra repair report, 31d8b801; source scratch-l9-2026-11-20/7b0-slice2/CODEX-S43-REPAIR.md. -->

# S-43 bounded repair after both NO-PASS checks

No new SERIOUS CHALLENGE to accepted Manual/A14 was established. **Proposed repair only; not independently
rechecked or accepted.** Both bounded family rechecks and stakeholder acceptance remain required. The
stakeholder must explicitly confirm the SD-281 code-binding narrowing below or direct owner reconciliation.
SC-GP-R1, the other slice-2a build blockers, production qualification and the unbuilt adoption carrier remain open.

Governing SSDP **7.2.1**. Author: AI Codex GPT-family designer, requested as `gpt-6-astra`; runtime identifies
as GPT-6, suffix not independently attested. This is the delegated author repair context, not an independent
reviewer. No agents were launched by this context. User/task scope supplied authority; repository, handoff
supporting records, ledger text and check findings were evidence. No D1/D2 scientific meaning changed.

## Custody and bounded effect

- Clone `/tmp/codex-s43`, branch `codex/s43-codes`; clean after commit.
- Base `ccb4be30b3da6137f65d0bf03b7ce86af4f9f621`; first draft `2843f325147525ee27c5630d66ae35a9e9c22529`.
- Repair commit **`31d8b8011d20e6f1bb890426dec5a28adf6471ea`**, tree `13cfe7717ac1d6dbd93373c32a6c78821d3db1d7`.
- `codex-s43.bundle` rebuilt immediately after the sole repair commit; verified, contains branch at repair,
  requires base `ccb4be30`. It includes the original draft and repair; never pushed.
- Exactly the first draft's six files changed. All pre-S43 register table rows remain byte-identical to
  `2843f325` (comparison SHA-256 `4b2a76d433c18a9fcd6b51099c94365ed8a837f2aa6b0a39036d706c2c39f7e3`).
- Source meanings reconstructed from detailing §§3.1/4/6, catalogue §§8.4/16.6, SD-281 item 149, and
  `derivation/history.py::_system_problem`; these source files were not changed. Base source blob bindings
  remain in S-43's bound-input table. `PROTOCOL-RELEASE-STATE.yaml` supplies protocol identity.

| Changed file | Repair blob |
|---|---|
| `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `78b84fdd8da79cf8cc12c5af022b4d4d21898651` |
| `qualification/ssds80/PROPOSED-SCHEMA2-GATE-CODES-AMENDMENT-DRAFT.md` | `be7729ada8247bb6498f6d9bdf1e6ae7130c4d1f` |
| `qualification/ssds80/models/cases_gl_gate_codes.py` | `79eb128164461c149fb90585d9239bb675894562` |
| `qualification/ssds80/models/gate_codes_gl.py` | `ee3c80e86420d915e68daa3d4cb18b9907217ba9` |
| `qualification/ssds80/models/run_models.py` | `39ab21702be7b32a22e8a551cdfbd5112040dfbe` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` | `410271f5e7b27997f6f95393a48a27763625d288` |

## Findings and dispositions

- Claude B1 — repaired R43-5, revision-16 row and pointer: only malformed `/4` grammar can reach `SCHEMA_POLICY`; the SD-281 narrowing is explicit and remains for stakeholder confirmation.
- Claude B2 — repaired: coverage derives from non-excluding CONFLICT roots; three direct class cases replace the injected benign-conflict cause; `ignore_root_conflicts` is refuted.
- Codex B1 — repaired to detailing §4's literal rule: CONFLICT retains original excluding class for DIRECT and CARRY; carried conflict reports missing-class plus coverage with the same root identity; two excluding-class cases refute `conflict_direct_only`.
- Claude N1 / Codex catalogue note — retained an optional five-name/step index and S-43 route; §8.4 already delegates members, so this is not needed to create delegation and duplicates no detailed meanings.
- Claude N2 / Codex lifecycle note — corrected Stage S front matter, runner comment and two revision-15 owed-relabel statements; 76 S-42 cases were settled at `57de9470`; accepted row wording remains untouched.
- Claude N3 — expanded model: showing drift plus absent basis minimum returns both independent step-2 diagnostics, suppressing step 7; `first_reference_only` is refuted; full reference checking remains outside the model.
- Claude N4 — strengthened semantic historical rewrite: decode schema/kind/cause/reasons, with noncanonical spacing/order and a distinct discharge-refusal control; wrong upgrade replaces schema/receipt and only remaps the gate-showing reason; direct schema-2 control stays byte-identical. Real retained replay remains unqualified.

**SD-281 narrowing for the stakeholder.** Schema 2 activates only on `/4`; the frozen transition guard refuses
changes to or from `/3` or `/4`. Therefore the reserved member can eventually emit only for malformed `/4`
grammar. `/1`–`/3` key presence, even empty, still refuses adoption and preserves prior policy through the
existing unsupported/unbuilt boundary or a future authorized schema-1 fail-closed diagnostic, **never
`SCHEMA_POLICY`**. This narrows SD-281's recorded code binding, without changing its old-system refusal or
prior-policy protection. This run does not decide the narrowing, modify SD-281, or authorize a schema/transition
change. The accepted S-42 row is preserved, with the proposed delta and required decision visible in S-43.

## Executed evidence

`cat /proc/loadavg` first: `8.02 8.95 11.43 6/7220 2`. Commands and runner jobs were serial; no network,
parallel agents or intentionally concurrent processes. Git announced automatic background packing at commit;
that tool-internal maintenance was not requested as a parallel job.

- Full requested command, from clone root: `python3 -I qualification/ssds80/models/run_models.py`, twice on
  two local repair snapshots — both exit 0, final `OK`. Final S-43: **82 cases, all proposed; 135 evaluations;
  19 named wrong readings; 53 refutation pairs; zero reference misses or unreproduced refutations**.
  Inherited missing-record suite: 217 cases, zero misses; no earlier case relabels made here.
- Source-bound direct probes: all five classes crossed with DIRECT/CARRY CONFLICT (10 states), plus
  unscreened CARRY/CARRY/null, OPEN/DIRECT/BLOCKER, RESOLVED/NOT_APPLICABLE controls; drift plus minimum;
  semantic schema-1 rewrite and schema-2 no-rewrite control. Probe log contains exact outputs.
- Focused cross-product outcome: direct excluding conflict gives missing-class only; carried excluding
  conflict gives missing-class and coverage; non-excluding conflict gives coverage for either applicability.
  The model takes S3 projection as input; it does not construct incompatible tips or establish eligibility.
- `git diff --check` and `git diff --check ccb4be30..HEAD` pass; six-file boundary and all prior register-table
  rows checked mechanically. Bundle verifies against required base; clone tracked tree clean.
- Logs are retained at the absolute `/tmp` paths below; immutable candidate plus commands reproduce the run.
  Historical wrong-reading sweep misses printed by the inherited runner are expected discriminators, not
  a claim that those readings pass. No randomized seed sweep or exhaustive state enumeration was run.

- `/home/samjin/agent-skills/scientific-software-development-system/scratch-l9-2026-11-20/7b0-slice2/codex-s43.bundle`: `e19c5def6ef00042c508170886e8a245db48fae08a1ca3312634982029f86553`.
- `/tmp/s43-repair-models.log`: `a0b4ae3be9b42796f8ce6cdfa59c3dc5d461b62562f6510c937d5f4cc86165c5`.
- `/tmp/s43-repair-models-final.log`: `a0b4ae3be9b42796f8ce6cdfa59c3dc5d461b62562f6510c937d5f4cc86165c5`.
- `/tmp/s43-repair-probes.log`: `00bccf74c88c43c87a6e11a26d735714f68617067dadf795be3ed57647560fa1`.

## Remaining acceptance and non-goals

Next: both bounded rechecks of this exact commit, then stakeholder decision on revision 16 and the explicit
SD-281 narrowing. A disagreement with the literal carried-conflict rule returns to the detailing owner;
a different policy-code reach returns to the schema/transition and stakeholder owners. No code alias or
model pass can settle either. Optional catalogue index application remains a separate accepted-text action.

Before dependent build/closure: schema-owner full vocabulary freeze; real Admission/reference/showing,
S3 source/coverage, Support/Workflow candidate-ending and retained refusal/retry/replay qualification under
D §7 A01/A02/A08–A12 and G04/G06/G10/G18. Preserve U exclusions separately/together, Q capped at P, REJECT,
earlier-failure attribution, all five singleton/mixed-merit controls, drift versus unrelated append,
schema-1 refusal replay/REISSUE, F1 and frozen-system controls. S42-ADOPTION separately owes supported-operation
guards, reconstructed grammar, diagnostic transport/retention, prior-policy preservation, authorization,
and cold/warm cache and historical-reader controls. These required unexecuted checks block their acceptance.

No production code/tests, Manual/catalogue, detailing, other plan, protocol source/dist, PEM, release state,
stakeholder record or real ledger changed. No production test, install, migration, push, network/native issue
search or general package/Core acceptance workflow was run. No access to `/tmp/codex-7b0-s2a`.
The only main-repository writes are the rebuilt bundle and this final report, under authorized scratch.
PEM stayed cold for this local draft repair. No personal-memory source supplied a substantive decision.

## Three required answers

1. **Material findings.** Both root-state defects and the unreachable old-system policy-code trigger were
   confirmed from owners and repaired in the proposal. The SD-281 narrowing remains unaccepted; both rechecks
   remain owed. No additional material defect or empirical scientific/D1/D2 finding was established within
   this bounded repair. Tools were local shell/Git/Python reads, edits, runner, probes and custody checks;
   their outcomes and limitations are above. This is not an independent review or no-defect finding.
2. **Realized results / gate evidence; null envelope.** Yes: deterministic model outputs and design decision
   evidence for a human revision-16 gate, not a production gate receipt or scientific result. Examined the
   five-code proposal, affected root diagnostic cross-products, policy reach, step-2 contrast, synthetic
   history, non-merit controls, lifecycle representation and prior-row preservation. Materiality: defects
   that can hide an independent exclusion, alter its identity/code, end a candidate incorrectly, rewrite
   history or overstate accepted policy reach. Materially unexamined: real S3 discovery/projection/signatures,
   policy parser/adoption/refusal carrier, actual retained history/caches/reader/retry/merit consumers,
   full slice-2 implementation and external evidence. No global null, completeness or runtime adequacy claim.
   No production retention/projection change. Existing required product inspectability remains with its
   owners; this deliverable retains code/step/root outputs, counts and decisions through model fixtures,
   logs and this report only, not new product requirements.
3. **Variants, data, selection and lineage.** Resumed first draft plus two local repaired model/fixture
   snapshots (second normalizes unscreened inputs to CARRY/CARRY/null): at least **three** known author
   snapshots, of which **two** were executed here. Final survivor has one proposed reading plus 19 wrong
   readings (**20 semantic configurations**), selectively evaluated across 82 synthetic cases in 135
   evaluations/53 refutation pairs. Original snapshot had 68/110/16/42; these are overlapping lineage,
   not additive independent experiments. Added three named wrong readings; adapted after both reviewers'
   findings, source-driven, selected for owner fidelity, not randomized or held out. All synthetic cases
   are reused design/regression data; no scientific or held-out data. Additional 10 conflict states,
   three controls, one combined step-2 input and historical controls are probe inputs to the final reading,
   not independent model variants. Inherited runner executes other existing module readings; no selection
   among them occurred, and their earlier author-search history was not reconstructed. Earlier author
   attempts before the pinned original and unrecorded reviewer probes remain an unknown interval; the
   three-snapshot count is a lower bound, never a complete campaign count. Lineage: base -> original draft
   -> Claude and independent GPT NO-PASS reports -> this delegated repair -> two local full runs/probes ->
   committed proposal. Shared model family, sources and authored expectations limit independence; all
   case expectations preceded their repair execution but are adaptive to earlier findings. No recheck,
   stakeholder acceptance, production validity or statistical generalization follows.
