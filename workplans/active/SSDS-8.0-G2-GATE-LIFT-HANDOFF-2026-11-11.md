# Hand-off: SSDS 8.0 G2 gate lift, after L7 (2026-11-11)

**This file is a hand-off between agents, not a workplan.** It governs nothing. The governing workplan is
`workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` (`protocol_version: 7.2.1`, revision 123), read with the
integration design `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` (revision 16) and the stakeholder record
`qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md` (items through 117, SD-186). Where
this file and those disagree, they win.

- **Branch:** `ssds-8.0-graph-native-architecture`.
- **HEAD at writing:** `22c074a8`.
- **Not pushed:** nothing has been pushed; pushing needs the stakeholder's explicit word.

## 1. Where things stand

**Stage D steps L1-L7 are built and checked.** L7 is complete through L7h; plan §4.9 holds the full records.
- **L7a-L7e:** the publisher, fences, readback and corruption halts, the integrating request, and `gated` lifted for
  item obligations.
- **L7f, the principal's candidate (I12; SD-179 to SD-181):**
  - an `AMEND` with its plan change integrates in one request, and so does a `CONTRACT` result;
  - a route-1 uncertainty takes the reviewed two-request path;
  - R121's refusal order: step 7's refusals are decided records-only, and the integration is withheld;
  - SD-182: a plan change that leaves its plan without an Objective is refused `SCHEMA_UNSUPPORTED`.
- **L7g, the §5.10 veto owner's plan-acceptance repair:**
  - SD-184: relief on the exact judged revisions;
  - SD-185: relief only from a later position;
  - SD-186: reach is the common-tightening rule, with compatible memory bindings, checked pairwise.
- **L7h, SD-183's condition-keyed `COORDINATE(plan)` after a `REJECTED` plan acceptance:** it is answered only by an
  `AMEND` that changes the condition.

**Everything runs on scratch compositions only.**
- F1 (GR13) is unchanged: `shadow_boundary` refuses every candidate on a real ledger.
- The production composition root wires no publisher, ref reader or clock (`NoProductionWiring`).
- No governed ref is published.

**The last evidence:**

| Check | Result |
|---|---|
| full suite | 3,241 tests, green but for two environmental errors: `test_input_binding` (no `hypothesis`), `test_installed_product` (no `build`) |
| R109's dump digest | unchanged |
| design models (`run_models.py --seeds`) | OK |
| judgment model, full `--mutations` | 56 mutants caught, exit 0 |
| last narrow re-checks | PASS from both families |

## 2. The next step: L8

L8 is the row in plan §4, at line ~168: "Phase G's integration-dependent pieces and the Stage S results". It has
not been surveyed or detailed. Read that row and §3 (the Stage S round), Phase G's §3 and §6, and §6 of the gate-lift
plan (fail closed until built: every item still marked "until L8"). L8 covers:
- the D4 of S-1 to S-7, as the round's rows settle them;
- the `ADMISSION` entries as intake objects, and the intake diff base after an overtaken, unpublished integration
  (GR14);
- the `INTAKE` brief's classifier-version input;
- promotion, restoration and carve-out end to end (SD-70), including the mode of a subject created after genesis;
- §19.1's union of obligations for a change touching several modes;
- multi-repository admissions;
- R30's widening to the escalation attentions (§4.8 R92);
- the items L7 deferred to L8: a human-produced candidate (`AUTH_WRITE_SCOPE`), `foreign_changes` against a
  never-observed `C_n`, and a human's unbound `TASK_RESULT` (R23, SD-158).

L9 (the unblocked §5 cases, then Phase G step 7b) and L10 (the exit, with one frozen candidate and a different-family
Review) follow.

## 3. Standing directives and constraints (binding)

**From the stakeholder, verbatim in substance:**
- Work continuously. Divide the work between Claude and Codex.
  - **Codex models:** GPT 6.1 Sol for regular and implementation work, GPT 6 Astra for complex and review work.
  - **Usage:** balance the two families' weekly usage, use more of whichever has more left, and always keep a
    cross-family review reserve.
- Make the regular decisions yourself. Resolve the questions you have a recommendation for, and batch only the
  genuine decisions for the stakeholder, at the end.
  - The stakeholder has answered each batch in the session's question form. Record every answer verbatim as a new
    stakeholder-record item with new SD numbers: the next item is 118, the next SD is SD-187.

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
- Apply the Lossless Representation Rule to plans and records.

## 4. How the work has been done (each step of L1-L7)

1. **A read-only survey** by a Claude subagent: code sites with file:line, gaps G1.. and possible challenges. It is
   written to `/tmp/claude-1000/<step>-survey/survey.md`.
2. **The detailing,** written by the author into the plan as readings R.. (L7 ended at R138), with the tests owed. The
   integration design is updated where the detailing corrects it. Commit.
3. **The detailing's checks,** both families at once:
   - **Codex (GPT 6 Astra):** a brief file plus a launch script.
   - **Same family:** a Claude subagent, reused across rounds through `SendMessage`, which keeps its probes.

   Repair, then a narrow re-check.
   - **Stop rule:** after about three rounds on one mechanism, or when a finding questions accepted authority, put it
     to the stakeholder as a `C..` item in design §6, a SERIOUS CHALLENGE where it is one, and keep the piece fail
     closed and named meanwhile.
4. **The build,** by a Claude subagent. It edits only `orchestrator/src/ssds/**`, `orchestrator/tests/ssds/**` and
   named qualification models. It commits nothing; the author reviews and commits. Each test cites its text and
   fails on the parent, which a temporary `git worktree` shows. Mutants are killed after a surviving no-op control.
5. **The build's checks,** both families with probes and mutants. The builder, resumed, repairs. A narrow re-check
   then runs on the reviewers' own probes. Record "checked" in the plan, with the status line's revision bumped.

**Recording.** Every round's findings and repairs go into plan §4.9-style records, and the plan's status line gains
`revision N, ...` at its front. Use the commit message style of `git log`, ending with:

```text
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

## 5. Practical mechanics and pitfalls

- **Test interpreter:** `/tmp/claude-1000/ssds-runtime-20261108b/bin/python`, run from `orchestrator/` with
  `PYTHONPATH=src`.
  - **Single module:** `-m unittest tests.ssds.<module>`.
  - **Full suite:** `-m unittest discover -s tests -t .`, about 30 minutes; run it in the background.
  - **`/tmp` is wiped by reboots, twice on 2026-11-08.** Rebuild with:

    ```bash
    UV_CACHE_DIR=/tmp/claude-1000/uv-cache uv venv --python /home/samjin/miniconda3/bin/python <dir>
    ```

    then `uv pip install --python <dir>/bin/python` the six dependencies in `orchestrator/pyproject.toml`, with
    `allowed_domains` pypi.org and files.pythonhosted.org. The memory file `ssds-test-interpreter.md` has the details.
- **Models:**
  - **Design models:** from `qualification/ssds80/models/`, `/home/samjin/miniconda3/bin/python -B -I run_models.py
    --seeds`.
  - **Judgment model:** from `qualification/ssds80/`, `python -I judgment_disagreement_model_check.py
    [--mutations]`. The full `--mutations` run takes more than 2 hours and prints only at the end, so give it no
    timeout.
- **Mutation runs** must inherit `os.environ`. A stripped environment makes the git/ssh fixtures fail and every
  mutant read falsely as killed.
- **Codex launch:**
  - Write `/tmp/claude-1000/codex-launchNN.sh` containing
    `cd <repo>; ~/.local/bin/codex exec -m gpt-6-astra -s workspace-write --color never "Read <brief> and carry it out
    exactly." > <dir>/log.txt 2>&1 < /dev/null &`, and start it with `run_in_terminal`.
  - Wait with `Monitor`, on `until grep -qx 'tokens used' <log>; do sleep 30; done`. Do not also match `error`: the
    log contains source text, and a false match ended one wait early.
  - Close the terminal tab afterwards (at most about six tabs).
  - Every brief says read-only, scratch under its own `/tmp/claude-1000/codex-*/` directory, no `~/.ssh`, `~/.ssds`,
    real ledger or network. It points to the reviewer's earlier records and probes.
- **Plan edits:** use short Python scripts that replace exact strings and `assert s.count(anchor) == 1`. One commit
  went ahead without its plan record because an anchor was not unique (it occurred inside a longer line); it was
  amended. Run `git diff --check` before each commit, and keep a single trailing newline.
- **Scratch evidence** (surveys, review records, probes) lives under `/tmp/claude-1000/` and does not survive a
  reboot. Commit discriminators as tests; never rely on the scratch.

## 6. Carried items

**For the end-of-run report to the stakeholder** (decided under the standing authority, not yet reviewed by the
stakeholder):
- **`retained_trees`:** `cli.Composition.retained_trees` is a read-only ledger-tree reader added to the production
  composition root (L7d K1), used only by the corruption check on a recovery entry.
- **L7f's readings:**
  - R118: "the plan's units" includes the manifest declarations of the plan's own parts;
  - R121: an accepted, records-only entry for a request carrying `candidates`, and a non-`COMPLETE` principal result
    decided records-only;
  - R122: Phase E's `PLAN_ACCEPT` lint wait is removed (catalogue §11.3);
  - R124: staleness of a `CONTRACT` candidate's result or review is an end, since the principal has no
    `REVALIDATE`; a clean `CONTRACT` result without `candidates` is refused.
- **L7f builder finding (3):** a principal's `DISCREPANCY` is not counted by `recurrence.discrepancy` (SD-150 reads
  item results only).
- **The SD-120 wording batch:**
  - §5.10 (d)'s order under SD-185;
  - invariant (g)6's narrowing;
  - §5.10 (b)'s restatement, and the Manual's §5.10 summary, under SD-186;
  - whether route 3's order rule should extend to transformation `REVIEW` and `CONFORMANCE`.

**Carried to L10:**
- the cost of repeated integration-commit computation;
- a checkpoint's reader composition;
- R100's noted readings;
- `work_key` omits memory `terms`;
- `ItemPart.prose` and `tightens` miss referenced Objective spans;
- an item-path result's route after a refused judgment (R128 is scoped to the principal path);
- a pin for `objective_referenced`'s fail-closed branch with an unreadable Objective.

**Usage at the last check:** Claude's week was at 53% (it resets on 2026-11-14). Codex's was somewhat higher, so
read both before allocating.
