# SD-132 second bounded re-check of the joint L10 and Phase G exit

## Serious Challenge disposition

SD-361 resolves the revision 122 SERIOUS CHALLENGE to SD-357. The stakeholder chose “Gate at that moment” in item 186. A later gate evaluates its own proposed write against the cap and floor at that gate. It carries no refusal forward from an earlier crossing that cleanup removed. There is no new Serious Challenge. SD-349 still carries F-G13C-1 as a known G2 limitation for Git older than 2.36. Qualification on a newer host remains later work.

## NO-PASS — `95ae852107256412f4fb32044711cf7bb83b1468`

The resource blocker is closed. The current readiness report still binds the superseded Phase G draft and asks the stakeholder to accept it. This is a new defect introduced by advancing the plan to revision 123. The SD-356 integration gate remains pending a passing re-check. The L10 exit, Phase G exit and Phase G plan still need stakeholder acceptance. G3 and G4 remain separate.

## Blocker 1 — CLOSED

SD-357 makes the task run and its completion writes a disclosed exception to the SD-343/344 gates. SD-361 qualifies the old “the next gate refuses” sentence. GR58 and the readiness report’s disk-limit row now give the same current-state rule. SD-348 still governs concurrent in-flight writers independently, and the sandbox size limit remains a production-task decision.

I reran the [revision 122 probe](../../scratch-l9-2026-11-20/l10-f418bba3/exit-review/temporary_output_probe.py) from a disposable copy with the candidate’s `Executor._complete`, `Executor._send`, workspace cleanup and `DiskGate`. Both arms began with 200,000 bytes of cap headroom and an 80,000-byte start estimate. Both wrote 400,000 bytes and crossed the cap before completion. The stand-in for the next append estimated 65,536 bytes.

| Output location | State at the next gate | Observed outcome |
|---|---|---|
| Run workspace | Cleanup removed the output and restored headroom. | The gate passed and the substitute journal recorded a decision. |
| Retained under the home | Cleanup removed the workspace and the 400,000 bytes remained. | The gate refused. The result remained journaled and undecided. |

In the pinned source, `dispatcher/realize.py:330` journals completion, removes the workspace and remeasures the home before `_send` at line 415. At `admission/engine.py:791`, `Admission.commit` estimates the entry, objects and margin and calls the disk gate before appending. At `ledger/resources.py:325`, the cap predicate is `size + estimate > disk_cap` and the floor predicate is `free - estimate < disk_floor`. That establishes the floor reading by source inspection. The probe held free space fixed and substituted submission and journal callbacks. It exercised real workspace removal and cap accounting on disposable files.

Candidate record locators are stakeholder item 185 at line 3022 and item 186 at lines 3048–3058 of `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, GR58 at `workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md:1163`, and the disclosure row at `qualification/ssds80/L10-PHASE-G-READINESS.md:51`.

## New blocker — Readiness report binds revision 122 for acceptance

**Owner:** readiness report, current binding and exit checklist. At `qualification/ssds80/L10-PHASE-G-READINESS.md:7`, the new paragraph cites SD-361 but still describes the repair as revision 122. Line 8 expressly binds revision 122, and line 436 asks the stakeholder to accept the plan “still draft at revision 122.” At the reviewed commit, the linked Phase G plan’s front matter and §9 identify revision 123. All three readiness references were accurate for the previous candidate.

**Failure scenario:** After a passing re-check, the stakeholder follows the readiness checklist and explicitly accepts revision 122. That assent does not bind the revision 123 plan being handed over. Revision 122 is the plan whose unconditional refusal wording the prior Review challenged. The project could integrate the corrected text while recording assent to the superseded text.

**Minimal repair:** Bind draft revision 123 in the current readiness header and the acceptance checklist. Keep revision 122 as the historical subject of the first re-check, and route the current exit sequence through the revision 123 re-check and SD-356. Confirm that the draft offered for acceptance is the same revision identified by the plan front matter. The original Case B, S-24 and pilot-permission dispositions remain closed at their reviewed scope.

## Non-blocking notes

- The copied R122 report is textually identical after normalizing link destinations. I checked 23 link occurrences. Sixteen target tracked files after interpreting the `:line` suffixes as locators. Fifteen use that convention, and the GR58 locator at line 1141 lands on a blank line immediately before the relevant subsection. Seven targets exist only in the supplied scratch packet and are absent from a clean clone of the commit. They are the paired probe, the original handoff, three position-8 artifacts and two suite receipts. The plan’s reference to the copied report itself resolves in the clone. The scratch paths are usable with the supplied packet. A repository-only reader needs the authorized evidence location and file links with separate line references. This does not change the finding based on the supplied packet.
- Item 186’s narrative “Only output that remains makes the gate refuse” is narrower than the operative SD-361 bullet. For example, with 50,000 bytes of cap headroom after all temporary output is removed, a proposed 65,536-byte write still refuses by the cap formula. This is a source-derived example. The governing bullet, GR58’s revised note and the readiness row give the correct rule. The unchanged `Executor._complete` docstring also retains the earlier shorthand about reaching the append gate.
- The readiness row now attributes the scratch-publisher evidence to the S-24 tests and uses Q12 2b-13e for the production pin. That pin stays unexecuted and assigned to the first authorized real publisher under SD-358. The readiness header now reproduces the source handoff’s root-suite wording, “435 OK, 3 skipped.” The raw historical root-suite counts were outside this re-check.

## Reviewer, candidate and evidence limits

GPT-family Codex, **`gpt-6.2-sol`** under SSDP **7.2.1**. The local launcher header names the model and its session ID matches the live `CODEX_THREAD_ID`. SD-355 records the different-family assignment and common authorship limits. I did not author the revision 123 record changes. The earlier Codex Review authored the paired probe, and Codex also authored portions of the baseline and the S-24 evidence. This re-check shares the previous probe, candidate code and fixtures. It independently inspected the new records, tested their binding and reran the existing probe in a new checkout.

- Candidate `95ae852107256412f4fb32044711cf7bb83b1468`, tree `bb0d9c422d38f70d54d05b11fe17e2b4676c8e13`, parent `638f6d266d589c0a36d868eb42432b651ef5a3af`.
- SD-353 frozen baseline `982247c7a548e7f7e01b0c507ba7dbe57b5799bd`, tree `3aab4deff738d3fdfd15d5337ebdea2039af3338`. The cumulative diff contains five Markdown paths only: the readiness report, stakeholder record, Phase G plan and the two historical Codex reports. The latest commit adds the R122 copy and edits the three records.

| Surface | Identical Git object at baseline and candidate |
|---|---|
| `orchestrator/`, including product, frozen surfaces, fixtures and tests | `a3ca089c055161a6c3f5f8c6a72b8e52108137ac` |
| `orchestrator/src/` | `aba7b59ead8234f249a9281644158defe3f84b95` |
| `source/` | `fac223837d8e113e6698d9839225bf7fea6b3b87` |
| `dist/` | `6bf729e45e9d110e1612264011dd57579cf49b01` |
| Packaged snapshot and profiles under `orchestrator/src/ssds/core/resources/protocol` | `f23715c49a447b859d495744f242d0312dade544` |
| Root `tests/` | `688009b117511f80f5ad87024bad9bc99d957022` |
| `PROTOCOL-RELEASE-STATE.yaml` | `1ba0135f3d34930867041b01fa48f1130970456a` |

The release-state record binds accepted-current 7.2.1 to public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. Both have the same canonical `source/` tree shown above. The frozen implementation, package and test receipts retain their original scope on the unchanged surfaces.

Executed the paired cap probe and the five root consolidation tests in two offline test processes. Both probe arms behaved as specified and all five tests passed. The Phase G YAML, whitespace, Git comparison and link inventory were checked separately. The consolidated tests check file placement and front matter. The stale readiness binding was found by reading the actual acceptance checklist. Common inputs included the owner record, both plans, readiness report, pinned product source and the prior Review records. The scope excluded a fresh full or installed suite, live Admission submission, ledger and signer inspection, a physical free-space or crash test, the private pilot and its permission materials, and production qualification. No sub-agents were launched. [Previous re-check](L10-PHASE-G-EXIT-RECHECK-638F6D266-CODEX.md)

## Four required answers

1. **Material findings.** SD-361 closes blocker 1. The new stale acceptance binding is a record blocker. Git confirms frozen-surface parity. Seven new link targets require the local scratch packet, and the governing resource text takes precedence over the loose narrative sentence in item 186.
2. **Realized results and null envelope.** Yes. The two cap observations, the five focused test results and the static checks are gate evidence. I targeted the revised disk guarantee, exact acceptance subject, inherited evidence applicability and new links because those could change SD-132’s disposition. The excluded areas are listed above. No scientific results were evaluated.
3. **Variants and selection.** One candidate was re-checked and compared to its frozen baseline and immediate parent. The inherited probe has two preselected arms with the same cap, estimate and byte count. It varies output placement to distinguish reclaimed space from retained usage. Both arms are reported. There was no product variant selection, tuning after results or held-out data reuse.
4. **Tensions against accepted D1/D2 authority.** The consequential judgment uses the D3 resource contract and exit-record binding. It relies on no accepted D1/D2 claim. The local delta leaves the earlier SC-U4 disposition and its qualification limits untouched. I did not search external issue systems or private records for upstream tensions.
