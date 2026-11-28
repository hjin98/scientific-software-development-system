(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author report: Stage S batch 14 (a plan's mode-only cutover, SD-260) drafted. Candidate: `claude/b14-plan-cutover` at `d475e946` above `53754860`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-BATCH14-PLAN-CUTOVER.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Batch 14 drafted and committed: a plan's mode-only cutover (SD-260), with F1 and F2

**No new SERIOUS CHALLENGE.** SC-7BI-S23-PLAN-WRITE-1 stays open until these rows are accepted and built, as SD-260 says. Two new facts from my probes bind the later repair; neither challenges accepted authority:

- **F1b.** With no `[domains.plan] acceptors` key, `Support.qualified` accepts any `ACCEPTANCE` for a plan. In the probe, condition 3 was met by a hand-placed human acceptance with no acceptor designated. Today the plan-write refusal hides this, so nothing is exposed. Once the exception is built, it would be exposed, so it must be closed with or before the repair.
- **F-CE.** The carrier's candidate already ends `5 out of scope` when the cutover record is admitted (position 5), before any integration. A repair made only in `integration_codes` would leave a carrier that can never integrate. The exception must go in one shared predicate that conformance, the candidate end and the Dispatcher precheck also read.

**Commit:** `d475e946` on `claude/b14-plan-cutover` in `/tmp/claude-1000/b14-plan`, base `53754860` (round-218), not pushed. Files:
- `/tmp/claude-1000/b14-plan/qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` (Batch 14 appended; front-matter status updated)
- `/tmp/claude-1000/b14-plan/qualification/ssds80/models/plan_cutover_gl.py` (new: model, wrong readings and cases in one file)
- `/tmp/claude-1000/b14-plan/qualification/ssds80/models/run_models.py` (one line: the module added to `S5_MODULES`)

Whitespace check is clean. Everything is marked PROPOSED.

### Rows and questions
- **S-39, the exception.**
  - **What it allows:** a write-set unit is excused only if its subject is a `PLAN` subject on `ssds-rules/4`, and that subject's admitted cutover record acts in the integrated transformation's frame for the carrier's unintegrated enactment. The unit must differ only in the governance mode that record enacts. That covers the plan subject and all its own parts, the residual part included.
  - **How:** every write-scope check treats those units as authorized by the record, not by the contract. The write set itself still contains them, so §1.2's "one set" stays true. Lint, the domain rule, `AUTH_PROTECTED`, conditions 1-6 (`ENACTMENT_CUTOVER`), steps 7-8 and refusals of the record itself are all unchanged.
  - **Step and owner:** Admission §8.3 step 3, the write-scope clause, at the integrating admission. The authority comes from the record as 7a-R3's lifecycle owner admitted it.
  - **Negatives N1-N14:**
    - SD-260's named cases: content, declaration, membership, a second plan, a non-cutover carrier, a fenced or overtaken carrier, every ruleset `/1`-`/3`;
    - further cases: role, scope or kind changes; records that are not acting; a missing condition (`ENACTMENT_CUTOVER` only); D1-D4 and the other staged kinds unchanged; unnamed evidence specifications.
  - **Positives P1-P5**, including a clean rebase and two plans each under its own record, all-or-none.
  - **Placement:** `/4` under SD-229, the same way SD-259 placed 7b-0. One limitation is disclosed: plan cutover integrations recorded as REJECT on `/4` fixtures before the repair stay recorded, while a harness that re-decides old requests would now decide them differently. The only retained history of that kind I know of is Codex's diagnostic bundle. If the check finds another such history, this reopens as a `/5` question.
- **S-40, F1 (C77, needs the stakeholder): what meets condition 3 for a plan. I recommend B.**
  - **A:** a fresh `PLAN_ACCEPTANCE` given in the cutover frame. Most faithful to the plan's own acceptance kind, but it needs a new record form; the largest repair.
  - **B (recommended):** an `ACCEPT` obligation is derived for the plan only inside its own cutover frame. It is answered by someone named in an explicit `[domains.plan] acceptors` list; if no one is named, the cutover waits. This closes F1b and reuses what 7b-i already built.
  - **C:** nothing is derived; only a designated human's hand-placed acceptance counts. Cheapest, but agents have no route.
  - **D:** the plan's existing plan-acceptance coverage is enough. No new record, but it relaxes the "prospective, in the carrying frame" wording, and SD-254 would have no effect on a re-cutover.
- **S-41, F2: no question asked.** I read it as settled by SD-260's membership clause, and the check should try to falsify that. A unit entering a native plan must come from a legacy plan, so the move changes both plans' membership and is refused for every carrier. 7b-ii's "pending" cell becomes an ordinary refusal test.
- **Proposed text and repair rows:** the Manual §1.2 and §13.2 lines; catalogue mirrors for §1.2, §8.3 step 3, §13.2 and §19.5 (condition-3 wording for each C77 option, plus the unit-cutover refusal); repair 7b-i-R13 with acceptance rows T29-T43, mutants included; and the proposed G2 register, gate-lift plan §4.11 and L10 changes.

### Probe and model results
- **Probes:** read-only, on synthetic signed `/4` scratch fixtures under `/tmp/claude-1000/b14-plan-probe/`, one process at a time, interpreter `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`. Scripts are in `scripts/`, outputs are `probe_f1.out` and `probe_f2.out`.
  - **Probe 1** (`probe_f1.py`) reproduced the challenge at this base:
    - write set `{plan.work, plan.work.item, plan.work.objective}`;
    - integration codes `{AUTH_WRITE_SCOPE, CONFORMANCE_FAILED}`;
    - Admission REJECT with those plus `OBLIGATION_PREDICATE_UNMET`;
    - mode, tenure and ref unchanged.
    It also reproduced F1: the carrying frame derives only `COORDINATE` and `MIGRATE`, and condition 3 is `False` until a hand-placed acceptance. It found F1b.
  - **Probe 2** (`probe_f2.py`) reproduced F2:
    - write set `p`, `s1`, `s2`, `u` (all PLAN) plus `ssds.manifest`;
    - candidate ends `5 out of scope` at position 4;
    - unit record refused `ENACTMENT_FRAME`;
    - integration codes `AUTH_WRITE_SCOPE`, `CONFORMANCE_FAILED`, `ENACTMENT_MISSING`, `OBLIGATION_PREDICATE_UNMET`.
    A cross-kind mirror (a unit leaving a legacy plan for a native D4 subject) fails earlier as an ill-formed frame. That is reported as geometry evidence only.
- **Model:** `cd /tmp/claude-1000/b14-plan && /tmp/claude-1000/ssds-runtime-20261115/bin/python -B qualification/ssds80/models/run_models.py`.
  - Result: `S5 plan_cutover_gl: 59 cases (59 proposed …); misses 0; refuted readings not reproduced 0`, overall `OK`, exit 0. I ran it twice; the second run was on the committed tree.
  - The 36 named wrong readings are all reproduced as failures. They are `literal`, `drop_mode`, `any_plan_unit`, `record_anywhere`, `all_systems`, `by_transformation`, and `built` (F1b).

### What I did not do
- No change to product code or tests, the Manual, catalogue, register, plan, ledger, `PROTOCOL-RELEASE-STATE.yaml` or the main repository; no push, no network, no test suites.
- No rerun of Codex's probes. Its retained bundle was not inspected.
- PEM validation was reused by identity (`origin/main` `af02a1ac`, blob `e389eea6`, the same as batch 13), not rerun.
- No exhaustive tension search; native issue trackers were unreachable.
- Not examined: 7b-iii's PLAN rollback label, where I only flagged that it may need to change and left it to its owner; and the check's F3 (the widened-scope task's issuance path).

### Required answers
1. **Material findings:** the exception as stated in S-39; F1 reproduced, with C77 open; F1b; F-CE; F2 reproduced and read as settled; the `/4` pre-repair REJECT limitation. No scientific findings. I launched no agents.
2. **Realized results or gate evidence:** none. I produced and ran synthetic engineering probes and a design model as decision support. That is not gate evidence or qualification. Null envelope:
   - **Examined:** the bound Manual and catalogue sections, SD-228 to SD-266, the 7a/7b-i/7b-ii detailing, the named code paths, the PLAN premise tests, and the two probe trajectories.
   - **Not examined:** real ledgers, a built repair, replay over the change, publication, the other 7b parts beyond the F2 surface, and older scratch.
   - **Materiality basis:** whether an accepted owner admits the exception exactly as SD-260 bounds it, and whether condition 3 has a producer.
3. **Variants:** no analysis or parameter variants.
   - **Design choices:** C77's four options, chosen to keep materially different owners and costs.
   - **Probes:** two fixture variants each. In probe 1, acceptors designated versus absent. In probe 2, the native-plan destination versus a cross-kind mirror. The first probe-1 run crashed on fixture call order; I fixed that and reran.
   - **Model iteration:** one edit before its first run, removing refutation labels a reading could not reproduce. That was done before execution, not after seeing results.
   - All data are generated fixtures; no held-out reuse. Lineage is my own work only; Codex's and the earlier check's runs belong to their own records.
