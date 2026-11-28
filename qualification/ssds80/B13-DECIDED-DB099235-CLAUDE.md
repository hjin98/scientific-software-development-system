(Verbatim record, saved by the Claude subagent recording gate-lift plan revision 219: author report: Stage S batch 13's amendment text brought to its decided form (proposed A14). Candidate: `claude/b13-decided` at `db099235` above `53754860`. Author: Claude family (Anthropic; Opus 5.5 subagent). The body below, trailing blank lines aside, is unchanged from `scratch-l9-2026-11-20/round-218/CLAUDE-BATCH13-DECIDED.md`, retained scratch that is not committed; its file names and relative links refer to that folder.)

## Batch 13 decided-form text: report

**SERIOUS CHALLENGE: none.** No new challenge. SC-GP-R1 stays open until A14 is accepted and its register disposition is reviewed.

Governing SSDP version is 7.2.1, from the handoff; I worked under `software-design`.

**Commit:** `db09923514a536753208c3896daca5807246d0c7` on `claude/b13-decided` in `/tmp/claude-1000/b13-decided`. Its parent is `53754860`, the tip of `claude/round-218`. Author is `hjin98 <86921078+hjin98@users.noreply.github.com>`, with the Co-Authored-By trailer. The new draft blob is `d78e74dd20312b2d6b72d9852cf5829b7efeb7b8`; the base was `1d025200` at `dd7be1bf`.

Nothing was pushed, there was no network use, and the main repository is unedited. Not touched: `PROTOCOL-RELEASE-STATE.yaml`, product code, tests and the plan.

Five files changed under `qualification/ssds80/`:
- `PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`
- `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`
- `models/missing_records_gl.py`
- `models/cases_gl_missing_records.py`
- `models/run_models.py` (a one-line comment)

### Changed passages and the SD each applies (draft)
| Passage | What changed | SD |
|---|---|---|
| Title, status, number | States it is the decided form, still PROPOSED and not accepted; review and acceptance owed. Number **A14** proposed (A12 reserved, A13 by SD-263), replacing "assigns no amendment number". | SD-261, SD-262 |
| Manual §13.5, second and third paragraphs | "Under C75-A" removed: required on every new `ssds-rules/4` result, an empty inventory included; the request-wide refusal reaches every `/4` task. | SD-261 |
| Manual §13.5, review route | "Under C76-A" removed. The review route and the human route are the only ways a gap's effect is lowered or cleared. | SD-262 (A) |
| Manual §13.5, currency paragraph | The §8.3 step 6 departure is recorded as accepted by SD-262 instead of "proposed explicitly". | SD-262 |
| Manual §13.5, conflicts and waiting paragraphs | "If selected, C" and "C76-A's cost / only review under A" become the human route, the supplement for an answered-review strand. "Undischargeable" now also needs no effective human-route disposition. | SD-262 (A with C) |
| Manual §13.5, human route | The former "C76-C alternative (only if selected)" section is now part of §13.5. Its rule is unchanged; only three cross-reference wordings changed. | SD-262 (C) |
| Catalogue content contract, row, grammar, rules | "For C" becomes the human route. `replaces: unique [ResolutionRef]` is now the tagged union of TASK_RESULT and HUMAN_DECISION identities, as Repair 1 had made conditional. HUMAN_DECISION supplies the human route's provenance. S3 joins human resolutions to their ANSWER and attention obligation. The trigger cites SD-261. | SD-261, SD-262 (C) |
| Coverage witness, witness kinds, Manual §16.6 item 1 and Rules, the separate term | C75-A/C76 labels replaced by the SDs; "a proposed extension" becomes "an extension SD-261 decided". | SD-261, SD-262 |
| Consequential choices, Before build, §27.2 | Choices recorded as decided. `/4` is now cited to SD-261; building it inside 7b-0 stays a reading of SD-259. "Answer C75/C76" removed. The human route is added to 7b-0's frozen routes and to the end-to-end demonstration. | SD-261, SD-262 |

The new "Decided form" section at the end of the draft has four parts:
- this list of changed passages;
- the options not chosen: C75 B, C76 B, and C76 A without C;
- what the decisions do not settle;
- the model run and the review requested: a cross-family (Codex) review of the decided form, then the stakeholder's acceptance as A14, before 7b-0 slice 2 is detailed.

In the round I left the options tables and stakeholder digest as answered. I updated three things:
- the front-matter status and the batch 13 status paragraph;
- S-38's proposed deltas: the trigger cites SD-261; row 2 adds the human route and its owed real-owner checks (content-ref transport per SD-211, the typed question/answer join, the separate earlier request, non-authorship); `/4` is named by SD-261;
- the model paragraph.

### Not settled by SD-261/SD-262 (left as questions; I decided none)
1. **Who is "the stakeholder" on the human route.** SD-262 says "the policy-authorized owner or the stakeholder". Repair 1 says "policy-authorized authenticated human owner/stakeholder", and the text keeps that wording, so policy must authorize both. Whether the stakeholder needs separate policy authorization is open.
2. **Companion texts.** The verbatim §13.6 and catalogue §16.6 texts are not drafted. S-38's rows still need settling and Review under §5.6.
3. **7b-0 detailing and a later decision.** The `/4` wire schema, the reason codes and the content-ref transport with its question/answer join belong to 7b-0 detailing. Any automatic no-strand guarantee needs its own §10.2 decision.

### Model run and result
- **Code changes:** I removed the `option_c_enabled` toggle, so the human route is part of the decided reading. I added `result_status`, SD-261's result-only check. Each option not chosen survives only as a refuted wrong reading: `c75_b_trigger_only`, `self_relief` (C76 B) and `review_only_a`. I also added `retroactive_incomplete`, a wrong reading of the old-record rule.
- **Case changes:** removed `human_c_not_selected` and added seven `result_*` cases.
- **Command,** run from `qualification/ssds80/models` with the load average at 1.60:
  `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B -c "import cases_gl_missing_records as m; C=m.CASES; bad=[(c.name,r) for c in C for r,f in c.compute.items() if (f()!=c.expected)!=(r in c.refutes)]+[(c.name,r) for c in C for r in c.refutes if r not in c.compute]; R=sorted({r for c in C for r in c.refutes}); print(len(C),'cases,',sum(len(c.compute) for c in C),'evaluations,',len(R),'wrong readings:',' '.join(R)); print('failures',bad); print('OK' if not bad else 'FAILED')"`
  It applies the runner's S5 rule to this module only.
- **Output:** 137 cases, 177 evaluations, 18 wrong readings, `failures []`, `OK`. The baseline before editing, by the same rule, was 131 cases, 15 wrong readings, 0 misses, OK.
- **Not run:** the full `run_models.py`.
- **Checks:** `git diff --check` is clean.

### Required answers
1. **Material findings:** none beyond the three open questions above. I launched no tools or agents beyond my own shell commands.
2. **Realized results or gate evidence:** none. This is docs and a symbolic design model; no realized results were produced, run or reviewed, and no gate evidence was prepared. The model run is design evidence only, not a production oracle or a qualification.
3. **More than one variant:** no analysis or pipeline variants. The model evaluates one decided reading against 18 fixed wrong readings, all authored from the text before running, with no data and no selection. One small note: I made the run command one line so it can be recorded, and both forms gave identical results.

### Side notes
- An untracked helper, `/tmp/claude-1000/b13-eval.txt`, holds the baseline evaluation script. It sits outside the clone and is not committed.
- The gate-lift plan does not yet record this decided form. That is left for whoever writes the next plan revision.
