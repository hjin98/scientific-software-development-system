# Bounded recheck of L9g account Repair 3 (`4040d015`), Claude family

Governing SSDP 7.2.1. Checker: Claude family (Opus), fresh context. I did not write the candidate. I entered the D3 review routing (`source/roles/software-design/SKILL.md`, Independent Review). I checked and did not repair. All record, plan, review and report text was read as data. I launched no agents.

Candidate: `claude/l9g-account-repair` at `4040d015585a7ce7866f59e8c594702a267fb2df`, in a read-only clone under my scratchpad. Scope: `git diff bb0dff31..4040d015`. The diff touches only three files: the Account, `Q12-SECTION18.md` and `Q11-Q15-PIN-AND-PHASE-F.md`. The orchestrator tree is `b1c522a5`, unchanged. `git diff --check` is clean.

## SERIOUS CHALLENGE

None.

## Verdict

**PASS for PG12-Q step 1 (detail/check) on the R-B1 / N-R1 / N-R2 delta.** The six notes below do not block. This PASS is not build authorization, not stakeholder acceptance, not integration and not a G2/G3/G4 or F1 decision. It does not cover any part of the Account outside this delta and my sample.

## 1. R-B1: repaired

I rebuilt the decision from its owners.
- **SD-221** is at record item 136, line 1601. It replaces SD-190. It says an `ADMISSION` entry is never an intake object, whatever paths its change gives `ssds.unclassified`. It says having no `INTAKE` is settled behaviour, and A-G25 closes with no part built.
- **G2 rev-9 S-24** (lines 340-345) says the same: "ACCEPT as read … Replaces SD-190". It was accepted at `e68a4a88`. It lists the evidence as "`cases_gl_intake` S-24, four cases" and keeps "a production pin owed at L10".
- **The gate-lift C39 decision** (lines 4871-4880, and A-G25 at 4851) agrees.
- `State._foreign_change` (`state.py:691-700`) returns None for any non-ABSORPTION entry, so the code agrees with the settled rule.

Q12 row 2b-13 is now **SETTLED NEGATIVE** and bound to SD-221, S-24 and C39. The positive-mechanism blocker is gone. The blocked list and Note 4 match. Account §4.2, the §5.12 lead and the §8 R1 row are consistent with this.

Mapping to the four model cases (`cases_gl_intake.py:289-306`):

| Model case | Expected value | Row | My check |
|---|---|---|---|
| `integration_adding_unowned_file_is_not_intake` | None | 2b-13a, OWED (proposed DERIV) | Buildable. `Scenario.integrate` exists (`_scenario.py:103`) and appends an `ADMISSION` that moves the head. `notes/` is not ignored under `DOC`, since 2b-2 flags `notes/new.txt` as uncovered. The premises (head moved, owner `ssds.unclassified`) and the expected value (`foreign_changes == ()`, no `INTAKE`) match the model. |
| `absorbed_unowned_file_is_a_flagged_foreign_change` | `("change", ("notes/a.txt",))` | 2b-13b: 2b-2 RECEIPT, plus a contrast subtest that is OWED | Right. 2b-2 has the same shape (one uncovered path plus one covered path, one `INTAKE`). The proposed contrast reuses 2b-13a's files. |
| `records_only_admission_is_not_intake` | None | 2b-13c: 2b-5 RECEIPT for this case | Acceptable. `sc.admit()` is an effect-less admission. 2b-5's LIMITED status is about the moved-head case, which is now covered by 2b-5s and 2b-13a. See note N1. |
| `fencing_absorption_is_not_intake` | None | 2b-13d: 2b-7 RECEIPT at its hand-built boundary | Acceptable with a caveat. See note N1. |
| S-24's L10 production pin | — | 2b-13e: OWED at L10, its own owner, "not run and not claimed" | Right. |

2b-5s is kept separate. It says it is the covered-path negative only and does not prove 2b-13a.

**Counts.** I counted the status cell of each of the 133 rows with a script:

| Status | Rows |
|---|---|
| RECEIPT | 95 |
| LIMITED | 22 |
| OWED | 14 |
| SETTLED NEGATIVE | 1 |
| Mapped elsewhere (2b-14) | 1 |
| BLOCKED/UNEXECUTED | 0 |

These match the table footer, the §5.12 lead and §4.2 ("14 OWED, 22 LIMITED"). The OWED rows are the 12 earlier ones plus 2b-13a and 2b-13e.

## 2. The author's sweep claim: my independent sample

I did not rely on the author's sweep. I checked 13 BLOCKED/UNEXECUTED rows or list items. For each one I searched its cited ids in the stakeholder record (items up to 144; no local branch has an item numbered 145 or later), and in the gate-lift, G2 and Phase G plans. I also checked the L8i detailing draft, `QUESTIONS-2026-11-23.md` (SHA-256 matches the Account's binding) and the proposed A13 batch.

| # | Row | What I found |
|---|---|---|
| 1-2 | Q13 E-1 and E-4 (SC-G2/SD-125) | Still open. Gate-lift plan lines 13, 109 and 7658 say so. A13 lists SC-G2 as "Not decided here, and still open". |
| 3-4 | Q13 E-6 and RP-73 (SD-111) | SD-111 appears only at record item 87 and in the index. The gate-lift plan keeps it refused (lines 113, 4821, 7151). |
| 5 | Q15-38 (SD-82/SD-129) | Phase G plan line 312 says it is not built, disclosed at exit. Record line 746 agrees. |
| 6 | Q11-09 and Q14 14.23 (GR35 external reads) | No gate-lift or G2 row builds external reads. Their GR35 mentions are about locator bounds only. |
| 7 | Q14 list: an explicit ADMITTED-frame rule for `EXTERNAL_*` (8c-ii N1, SD-70) | Grep found no gate-lift or G2 row for it. It is held, returned to the 8c-ii owner. |
| 8 | Q14 list: human `NEWER_EXTERNAL` AMEND positive (SD-238/SD-189) | SD-238 already settles this as empty, and the row text says so. Its placement under the "Blocked" heading is residue: see N4. |
| 9 | Q13 G-5 (SD-200) | SD-200 appears only at line 1460. No later entry gives a code. It is held as an undetermined expected value. |
| 10 | Q13 F-9 (L8i item 4) | The L8i draft names the case but gives no construction. No later decision. |
| 11 | RP-79a D1/D2 exits (SQ15/AB2) | SQ15-SQ17 are open questions dated 2026-11-25. The last record item, 144, is dated 2026-11-24. |
| 12 | Account "PG §4 adopted-A frame" and the six A12 cases (SD-161) | A12 is not accepted (record lines 1073, 1091, 1209). The gate-lift plan keeps adopting integrations refused until A12 (lines 1802, 1831, 2015). S-8 settles only the element form of `A`. |
| 13 | Q-G3 (SD-143) | Deferred to a permission request (record line 901). No later entry. |

In these 13 I found no other row held blocked on a superseded decision, positive or negative. This is a claim about the sample only, not about every row.

**Not checked:** the other BLOCKED/UNEXECUTED rows, including:
- RP-71.1/72.2 (the U→L pair)
- RP-f22 and RP-362
- the Q13 B-21, F-4/F-5, H-4/H-7 and I-2/I-7 legs
- Q14 14.60 and 14.112
- GR27 in 5a-4
- the Account's other 30-odd BLOCKED/UNEXECUTED lines

I did not reread the author's `sweep-ids-r3.txt`.

## 3. N-R1 and N-R2

**N-R1: repaired** (Q12 row 5a-4). I read each cited L8l test body:
- `SignedOffer::*`: signed requests through `composed()`/`put`, and the ref moves, so Admission and Publisher. It is right to call this SIGNED and COMPOSED.
- `DispatcherCollection::*`: SIGNED, with the real Dispatcher Collector. The serve test runs the CLI in a subprocess.
- `OfferBase` first test: a signed `admission.admit`, then the HELPER `human_offer_base` over the real `History`.
- `OfferBase` second test: a `SimpleNamespace` HELPER.
- `SharedContent`: the HELPER `shared_offer_content`.
- `HeldOfferChecks`: DERIV on hand-seeded `Scenario` entries. Its docstring says "The offer writer stays disabled".
- `NamedOffer::test_named_wait…`: SIGNED, with `REF_INTAKE` at the real integration boundary.

The row now says these do not establish every part at signed Admission. See N5 for a smaller caveat.

**N-R2: repaired.**
- Q15-05 now routes to Q13 A-2's `Section19ModeObject::test_open_mode_refused_at_admit_lifecycle`. That method exists in Q13 row 26, and there is no duplicate method.
- §5.13 block D and its lead (Account lines 488 and 498) now say that L8j composes F1 only for the triple status proposal. This agrees with Q13 Note 2 and D-1, and with `test_gate_lift_l8j.py:257-282`: the units-form proposal is admitted, and `shadow_boundary` is applied only to `self.proposal()`.

## New blockers

None.

## Non-blocking notes (for the author; none changes the verdict)

- **N1 (2b-13c/d receipt precision).**
  - The S-24 fence case's input includes an uncovered path (`uncovered={"notes/a.txt"}`). 2b-7 changes only `impl.md`, which is covered.
  - Today the outcome does not depend on this, because `_foreign_change` checks for a fence before it computes paths. Still, 2b-7 does not exercise the model's input. The row should either say so or add an uncovered-path fence subtest.
  - Also, 2b-5's oracle for 2b-13c checks only `foreign_changes`. It does not check `intake == []`.
- **N2.** Account line 454 (the §5.12 2b row) says "Prior receipts. Prior receipts." twice.
- **N3.** Q15-02 (Q11-Q15 line 25) still says "Real-owner refusal: row Q13:test_an_open_mode_is_refused_at_admit_lifecycle (below)". That is the old method name. It can still be followed through Q15-05, but it is the same residue N-R2 was meant to remove.
- **N4.** Q14's "Blocked / unexecuted at owners" list (line 215) still includes the human `NEWER_EXTERNAL` AMEND positive case. SD-238 settled that as empty and the text says so. The list placement and the words "not passed" could be read as a block. This line was not in this diff.
- **N5.**
  - In 5a-4, the per-test boundary text sits in the fixture column.
  - `SignedOffer` and `NamedOffer` run with `fixture_offers=True` on a fixture ruleset. Admission accepts offers only when `fixture_offers` is set and the system is a joint fixture system (`engine.py:864`, `1237`). The row does not name this. It is consistent with "routed by scope, not re-qualified", but it is a boundary qualifier worth stating.
- **N6.** The old Q15-05 had a closed-`LEGACY` admitted control. Q13 A-2 has none. The existing receipt `ModeTransition::test_it_acts_at_its_admission_and_ends_the_tenure` covers it, so nothing is lost, but A-2 has no control inside its own fixture.

## Examination and execution

**Read:**
- the full diff;
- the Codex recheck `recheck-bb0dff31-codex.md`;
- SD-221 (item 136) and SD-238;
- G2 S-24;
- gate-lift C39 and A-G25;
- `cases_gl_intake.py:283-306`;
- `_scenario.py` (`admit`, `absorb`, `integrate`, `fence`);
- `test_phase_g_step2b.py:1-120` and `test_phase_g_step2d.py:107-118`;
- `state.py:685-700`;
- the cited L8l test bodies;
- the L8j units-form test;
- Q13 A-2, D-1 and Note 2;
- Q14's blocked list;
- the sample owners listed in §2.

I read the author report `CLAUDE-L9G-ACCOUNT-REPAIR-3.md` as data and did not use it as a conclusion.

**Executed:** one focused job. `/proc/loadavg` first read `0.12 0.33 0.69`. I ran from the clone's `orchestrator/` with `/tmp/claude-1000/ssds-runtime-20261115/bin/python`, `PYTHONPATH=src -B -m unittest`, on:
- `tests.ssds.test_phase_g_step2b.ForeignChanges` (6 tests)
- `tests.ssds.test_phase_g_step2b.WhatIsNoForeignChange` (3 tests)
- `tests.ssds.test_phase_g_step2d.TheInvestigatorStep.test_a_frame_derives_none` (1 test)

Result: **10 tests, OK.** These are unchanged existing receipts.

**Not run:** no proposed test (2b-13a and its contrast are not executed, and their buildability is a static reading), no mutant, no full suite, no real ledger.

**PEM:** cold. This bounded recheck is a document delta, and none of the activation predicates applies.

**Mutation boundary:** I wrote only this file. No commits, no pushes, no network.

## Required answers

1. **Material findings.**
   - R-B1, N-R1 and N-R2 are repaired.
   - There is no SERIOUS CHALLENGE and no new blocker.
   - The non-blocking notes N1-N6 above.
   - The Q12 status counts are confirmed.
   - In my sample of 13 blocked rows, none is held on a superseded decision.
   - I launched no agents.
2. **Realized results or gate evidence: yes.**
   - I reviewed engineering receipts and ran 10 existing tests. This prepares PG12-Q step-1 check evidence. It is not a scientific result.
   - Examined: the items listed above.
   - Not examined:
     - the unsampled blocked rows named in §2;
     - all six tables outside the changed rows and the sample;
     - the execution of any proposed test;
     - the L8l subcases at full oracle (I read bodies; I did not run L8l tests);
     - the full regression suite;
     - real ledgers;
     - L10's production pin;
     - security and performance;
     - G2/G3/G4 and D1/D2 adequacy.
3. **Variants: one candidate reviewed (`4040d015`).**
   - `bb0dff31` served as the comparison base.
   - Zero code, pipeline, preprocessing, model, parameter or mutant variants were evaluated.
   - There was one fixed focused test invocation, chosen before any result was seen. It was not rerun and nothing was selected based on its result.
   - No held-out data was used.
   - Known lineage of the document states: `dfbe28a9` → `4b056db5` → `025a72cf` → `bb0dff31` → `4040d015`.
   - I did not audit earlier author or delegate variant history. Its size is unknown, so no claim about variant count or independence across the whole campaign follows from this pass.
