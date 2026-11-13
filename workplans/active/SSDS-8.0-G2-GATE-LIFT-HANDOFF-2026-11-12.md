# SSDS 8.0 G2 gate-lift: hand-off, 2026-11-12

This hand-off replaces `SSDS-8.0-G2-GATE-LIFT-HANDOFF-2026-11-11.md` for resuming. It is not a workplan.
- **Governing workplan:** `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`, now at **revision 139** (HEAD `c129c567`
  on `ssds-8.0-graph-native-architecture`).
- **Read with:** `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` (revision 16) and the stakeholder record
  `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`. The next item is **118**, and
  the next SD is **SD-187**.
- **Protocol:** SSDP 7.2.1.

## 0a. Update, 2026-11-13 morning (supersedes §0 where they differ)

- **Plan:** at revision 151 (HEAD `22c4188b`).
- **L8e:** built, repaired and merged (`ce070bc2`, `c5072d93`). The member guard now runs on every entry path:
  step 2, `admit_lifecycle` and genesis.
- **L8f (S-2):** detailed at revisions 145-148; the same-family check PASSED at revision 147.
  - **Building now**, in `.claude/worktrees/agent-aef82ce13a28cb7fe`, uncommitted, from
    `/tmp/claude-1000/l8-build-f/brief.md`.
  - When it reports: commit on that branch, verify, cherry-pick, record.
- **L8g (S-6):** detailed at revisions 149-151; the same-family check PASSED at revision 150. Its build follows L8f's
  merge, since both edit `checks.guarded_member`.
- **Codex:** at 95% until its reset at 2026-11-13 18:05 CST. The remainder is held as the cross-family reserve.
  - After the reset, Codex checks L8f (detailing and build) and L8g's detailing.
  - Briefs: `/tmp/claude-1000/l8f-check1/brief.md` and `/tmp/claude-1000/l8g-check1/brief.md`; write Codex
    variants with `codex/` scratch dirs. Launch scripts as in §5.
- **Decided under the standing authority, for the end-of-run report:** L8g's designation key also gates
  `PROJECT_FORK` (R171, T-G2), and GR37's `of` is kept (T-G1).
- **Still waiting on later work:**
  - L8h (after L8g), L8i (C40), L8j, L8k (C41), L8l (after L8f), L8m (C37's Stage S round), L8n (C38);
  - the Stage S rounds for C37 (SD-188) and C39 (SD-190).
- **All L8 scratch** is mirrored in `scratch-l8-2026-11-11/`.

## 0. Update, later on 2026-11-12 (supersedes §1, §2 and §6 where they differ)

- **L8e's detailing is checked:** plan revisions 140-142. Codex passed revision 140; the same family passed
  revision 141's probe re-check.
- **C36-C41 are answered,** all as recommended: stakeholder record **item 118, SD-187 to SD-192** (`a457bb37`).
  Plan revision 143 marks them. The next item is **119**, and the next SD is **SD-193**.
- **Running at this update:** the L8e build, by a Claude builder in a `.claude/worktrees/agent-*` worktree, from
  `/tmp/claude-1000/l8-build-e/brief.md`. Its output is uncommitted in that worktree.
- **Next:**
  1. Commit the L8e build on its worktree branch.
  2. Check the build in both families, with the real-Admission and salvage gates exercised.
  3. Cherry-pick it onto the branch and record it in the plan.
  4. Then, as the answers unblock them:
     - the Stage S rounds for C37 (SD-188) and C39 (SD-190);
     - L8f (S-2);
     - L8g and L8h (S-6, S-7);
     - L8i (C40), L8j, L8k (C41), L8l (S-4), L8m (after the C37 round), and L8n (C38).
- **Codex** was at 93% of its weekly window; it resets 2026-11-13 18:05 CST.

## 1. Where things stand

**Done and merged (nothing pushed):**
- **L8a (R139) and L8b (R140):** built (`952969a3`, `75a3c3e9`) and checked by both families. Plan revision 135.
- **L8c (R141-R143) and L8d (R144-R149):** built (`13c75a02`, `e7a7ca6a`) and checked by both families. Plan
  revisions 129-137.
  - Codex's first build check raised two SERIOUS CHALLENGEs against this plan's own L8c detailing. Revision 136
    resolved them with R142's role test and issue-time counting.
- **Suite:** 156 modules, 3,039 tests, 0 failures, 0 errors, 10 skips.

**In progress: L8e (L1c's closed forms, R150-R160).**
- **Detailed:** revision 138 (`1c0b7ff8`). Its checks by both families were NO-PASS; revision 139 (`c129c567`)
  repairs them.
- **Running at hand-off: the narrow re-checks of revision 139.**
  - Codex (GPT 6 Astra), in the user's terminal tab c3. It writes `/tmp/claude-1000/l8e-check2/codex/record.md`;
    its log is `.../codex/log.txt`, and it is done when that log has a line exactly `tokens used`.
  - A same-family Claude subagent writing `/tmp/claude-1000/l8e-check2/claude/record.md`. It may not survive the
    session; if its record is absent, rerun it from `/tmp/claude-1000/l8e-check2/brief.md`.
  - Copy both records into `scratch-l8-2026-11-11/l8e-check2/` as soon as they exist: `/tmp` is wiped by reboots.
- **L8e's build waits on C36.** Formats only; every new form stays gated until its consumer.

**After L8e's checks pass:** put **C36-C41** to the stakeholder in one batch (§2), record the answers verbatim as item
118 onwards (SD-187 onwards), then detail and build what the answers unblock.

## 2. Owed to the stakeholder: C36-C41

The full questions are in the plan, §4.10, "Owed to the stakeholder". The author's draft recommendations are in
`scratch-l8-2026-11-11/c36-c41-draft.md`:
- **C36:** confirm L8e's in-place schema changes, policy keys and reason codes, as widened at revisions 138-139.
- **C37:** R30's widening.
  - Recommended: a Stage S round drafts what `ACKNOWLEDGE`, `ANSWER` and `REDIRECT` do for each attention, F-e's
    and the spent `INTAKE` budget's included. Interim waits stay meanwhile.
  - Also confirm that the two `ESCALATE` realizations coexist.
- **C38:** the human content paths.
  - Recommended: a narrow lift of R23/SD-158. A human's unbound `TASK_RESULT` is admitted only to carry the plan
    change of their own `AMEND` on a human-held coordination.
  - Other human content keeps S-4's offer route.
- **C39:** an integration that adds uncovered paths.
  - Recommended: a Stage S round extending S-2 with an admission-entry target.
  - Interim: no `INTAKE`, as today.
- **C40:** the modes of new and promoted subjects. Recommended:
  - a new subject takes the mode of the subject whose bytes it covers;
  - over `LEGACY(p)` bytes it is a carve-out needing `LEGACY_RELEASE`;
  - for a `LEGACY(p)` `A`, `LEGACY_RELEASE` stands for the legacy process's acceptance;
  - for an `UNGOVERNED` `A`, §7.6's acceptance is of the promoted subject, by its domain's acceptor.
- **C41:** leaving `LEGACY(p)`. Recommended:
  - the subject-level `LEGACY(p)` → `UNGOVERNED` transition also requires `LEGACY_RELEASE`;
  - step 7a's window goes to L9 with 7b;
  - L8k builds non-NATIVE unit moves in their carrier's frame.

**End-of-run report items** were decided under the standing authority and are not asked:
- R144's empty investigator `params`;
- R148's real-ledger known deviation;
- R149's version binding and open-refusal lifecycle;
- revision 136's role test and issue-time counting;
- L8a test 10's Admission reasons, with the S-2b wording sent to SD-120;
- L8e's fail-closed deferrals: NATIVE unit transitions to L9, the reconstruction minimum to L9, the legacy-owner key
  to L8k, and the consultation fields optional until L8g;
- the earlier hand-off's §6 items.

## 3. Standing directives and constraints (binding; unchanged from the 2026-11-11 hand-off §3)

**From the stakeholder, verbatim in substance:**
- Work continuously. Divide the work between Claude and Codex.
  - **Codex models:** GPT 6.1 Sol for regular and implementation work, GPT 6 Astra for complex and review work.
  - **Usage:** balance the two families' weekly usage, use more of whichever has more left, and always keep a
    cross-family review reserve.
- Make the regular decisions yourself. Resolve the questions you have a recommendation for, and batch only the
  genuine decisions for the stakeholder, at the end. Record every answer verbatim as a new stakeholder-record item
  with new SD numbers.

**What is never permitted:**
- No real-ledger access (`ssdp-shadow-3`) without explicit per-access authorization, and each step-10 request is
  prepared and signed by the user, one at a time.
- No `ssds.protocol` import, no external repository access, and no live model calls or campaigns except as directed.
  Codex is directed.
- No push.
- F1's real-ledger boundary stays frozen (GR13), and Q-G3 stays deferred.
- `~/agent-skills/scientific-software-development-protocol` is read-only: `git log` and `git show` only.
- Never read `~/.ssh` or `~/.ssds`.
- Do not work around permission-classifier denials.

**Repository rules:** read `AGENTS.md`.
- Enter `source/roles/*/SKILL.md` for D1-D4 work.
- Do not hand-edit `dist/` or protocol snapshots.
- Apply the Lossless Representation Rule.
- Commit messages end with "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>".

## 4. Method per step (as L1-L8d)

1. A read-only survey by a Claude subagent.
2. Detailing as readings R.. in the plan, then commit.
3. Checks by both families: Codex Astra and a same-family Claude subagent.
4. Repair, then a narrow re-check. After a small repair, rerun the reviewer's own probes rather than a full pass.
5. The build, by a Claude subagent in an isolated worktree. It edits only `orchestrator/src/ssds/**` and
   `orchestrator/tests/ssds/**` and commits nothing.
6. The author commits the build on the worktree branch, the build is checked by both families, and the author
   cherry-picks it onto the branch.

**Lessons from L8:**
- Build checks must exercise the **real Admission**. Legality-only or helper-only tests let mutants survive twice
  (L8b, L8c). Ask every builder for signed-request tests where the plan names Admission.
- Gates need an explicit owner at each layer: kind or target, member, lifecycle opt-in, and salvage (L8e).
- Verify a reviewer's discriminating mutant yourself against the repaired tests before merging.
- A Python edit script that fails partway still lets a following `&& git commit` run when it is on a separate line.
  Check the result before committing.

## 5. Environment

**Test venv.** `/tmp/claude-1000/ssds-runtime-20261112` (uv, miniconda 3.13 base, six deps). It is wiped by reboots;
rebuild it under the same name:
- `UV_CACHE_DIR=/tmp/claude-1000/uv-cache uv venv --python /home/samjin/miniconda3/bin/python <dir>`;
- `VIRTUAL_ENV=<dir> uv pip install typer pydantic python-frontmatter packaging cryptography pyyaml`, with
  `allowed_domains` pypi.org and files.pythonhosted.org.

Run tests from `orchestrator/` with `PYTHONPATH=src <python> -m unittest tests.ssds.<module>`.

**Codex.**
- **Launch:** write a script that backgrounds `~/.local/bin/codex exec -m gpt-6-astra -s workspace-write --color
  never "<pointer to brief>" > log 2>&1 < /dev/null &`, then run `bash <script>` with `run_in_terminal`. Tab c3 was
  in use.
- **Usage:** Codex was at 92% of its weekly window at hand-off, and resets 2026-11-13 18:05 CST. One more narrow
  review fits; keep the cross-family reserve.
- **Claude:** the 5-hour limit was hit four times this run.

**Scratch.** The untracked `scratch-l8-2026-11-11/` at the repository root mirrors every L8 survey, check, build
report and probe, through `l8e-check1` and `l8e-survey`, plus `c36-c41-draft.md`.
- **Never commit it.**
- Delete it once the findings are in the plan and the L8 checks have closed.

**Worktrees.** Two builder worktrees are merged and can be removed:
- `.claude/worktrees/agent-afbb665441e7f307d` (L8a/L8b, branch head `e455b68a`);
- `.claude/worktrees/agent-a77a0189b5fda841d` (L8c/L8d, branch head `bb26940d`).

Many prunable `/tmp/claude-1000/wt-*` entries from earlier steps can be cleared with `git worktree prune`. Other
worktrees there are not this run's: leave them.

## 6. Next steps, in order

1. Read the two `l8e-check2` records, or rerun them from `/tmp/claude-1000/l8e-check2/brief.md` if they are lost.
   Repair as revision 140 if NO-PASS, then narrow re-check.
2. Put C36-C41 to the stakeholder, using the question form (at most four per form, so two forms), with the
   recommendations of §2. Record the answers verbatim as item 118 onwards (SD-187 onwards).
3. Build L8e once C36 is confirmed, then detail and build L8f-L8n as the answers allow. The plan's §4.10 table gives
   each part's dependencies.
4. L9 and L10 follow, per the plan.
