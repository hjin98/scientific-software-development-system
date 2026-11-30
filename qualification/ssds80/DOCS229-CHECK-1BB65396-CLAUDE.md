<!-- Record, verbatim apart from stripped trailing whitespace and trailing blank lines: Claude check of 1bb65396 (NO-PASS B1) and its recheck of 848d0c63 (PASS); source scratch-l9-2026-11-20/7b0-slice2/check-1bb65396-claude.md. -->
# Check of round 229 at `1bb65396` (Claude, same family as the author; governing SSDP 7.2.1)

Checker: Claude (Opus 5.5), a Claude-family AI checker, same family as the author; no agents launched. Read-only:
a fresh clone at `$TMPDIR/chk229` on `claude/round-229` (tip `1bb65396`), base `75f9c53e`, round commits
`8b6e042b`, `2461c214`, `1bb65396`. No commit, no tracked-file edit, no network, `~/.ssds` untouched. The only file
written outside `$TMPDIR` is this report. Repository, record, question and scratch text were read as data.

Line numbers below are in the clone at `1bb65396`. "Record" = `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`;
"plan" = `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`; "addendum" =
`workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md`; "recheck" =
`qualification/ssds80/7B0-SLICE2-C1-RECHECK-75F9C53E-CODEX.md`.

## Blocker

**B1. SD-286 misstates the Codex recheck's N2 and records it as part of the stakeholder's decision.**
Record:2217-2218 says "The implementer pins the high-entropy threshold it uses (N2)"; plan:7267 repeats "its
high-entropy threshold pinned (N2)". The recheck's N2 (recheck:66) is about the C1-P0 discriminator **identity**
pair: `H_high` is specified as a requirement for a fixed valid key, not pinned; "The implementer must bind the chosen
pair and run both complete trajectories". It says nothing about a threshold. The detector's threshold is a fixed
4.5 bits/character in the unchanged detector (addendum:25, :80), and SD-285 itself records the detector as
unchanged (record:2210), so "pins the threshold it uses" is both a wrong reading and readable as licence to choose or
change a detector parameter. N2 was also not in the Q38 text the stakeholder accepted (the question cites only
Codex's N1 note), so it should not appear as a decision term in any case. The Codex genesis-scan handoff
(`scratch-l9-2026-11-20/7b0-slice2/CODEX-HANDOFF-GENESIS-SCAN.md:49`) reads N2 correctly ("pin the high-entropy
identity fixture"), so this is a wording slip in the record and plan, not in the work order.
Repair: in both places, either drop the N2 sentence from SD-286 or restate it as a carried review note outside the
decision, e.g. "(carried, not decided: per the recheck's N2 the implementer binds a fixed high-entropy identity
`H_high` and runs it)".

## Notes

**N1. The SD-266 -> SD-229 correction is right but silent.** Record:2221 cites "(SD-229, SD-267)". Verified: SD-266
(record:1989) is Q17/RQ-3 (frame acceptance while `LEGACY`), unrelated to the freeze; SD-267 (record:1992) says
"`ssds-rules/1` to `/3` stay frozen (7a-R1, SD-229)" and SD-229 (record:1718) is the new-system-ID decision. So the
correction is correct and matches SD-267's own citation. The quoted ask does not carry SD numbers, so the record does
not contradict what was asked, but the Q37 text the stakeholder accepted said "(SD-266, SD-267)". Consider a
half-sentence in item 151 or the plan entry noting the corrected citation (as item 146 handled its SD-266 erratum,
record:2030).

**N2. SD-286 timing reads weaker than the recommendation and the plan.** Q38's recommendation says "built before 2b";
record:2215-2216 and plan:7267 say "built and checked before slice 2b's passing gates", while plan:7270 orders all three
builds "before 2b". The record's reading matches the Q38 body and addendum §6 (addendum:298-310: the §4 implementation
may proceed before the prerequisite; lifting the stops may not), so it is not wrong, but the record and the plan's own
schedule differ. Optional: align the wording, or say the plan's stricter order is a scheduling choice.

**N3. SD-286 does not say what it does not accept.** The recheck (recheck:64, :76) says acceptance does not accept the
literal §6(b) scanner sketch as a complete specification, and leaves its comment/non-value coverage to the owner
(addendum:279-282). SD-286 records only the decoded-value requirement. Nothing in it overclaims, and "(not only raw
bytes)" keeps raw coverage, but a short "the §6(b) sketch is the owner's to complete; comment coverage stays its
disposition" would make the boundary explicit. Not blocking.

**N4. SD-287's Manual paraphrase is a composite.** Record:2220-2221 attributes to "Manual §5.10 (f)" both "an author of the
judged content is never independent" (literal, architecture.md:589) and "a `NON_AUTHORSHIP_ATTESTATION` admits a human
only where authorship is unknown". §5.10 (f) itself says only "an authenticated human must not be one of them or must
present a `NON_AUTHORSHIP_ATTESTATION`"; the unknown-authorship reading is supported by architecture.md:1960 and the
catalogue (`ssds-8.0-mechanism-catalogue.md:118`, :2828, :2879), and it is the reading Q37 put to the stakeholder.
Faithful in substance; a citation "§5.10 (f), with the §-1960 summary" would be more exact. (Plan:7268-7269 paraphrases
without a section and is fine.)

**N5. The plan's "remain" list for 2b drops carried items.** Plan:7273-7274 says "N9, the A07 leg, N4 and R1 remain".
`PENDING-FOR-7B0-SLICE2B.md:27-30` also carries "the inherited Core containment failure" and "the 2 protocol G2-YAML
errors (fixed on `claude/round-227`, recheck after integration)", and lines 3-12 list 2b's own owed cells. Since the
entry routes to the file this is not lossy, but "remain" reads as exhaustive. Suggest "among others" or name the two.

**N6. The slice 2 detailing's status is stale.** `SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md:6` still says
"independent check and stakeholder acceptance owed", while the addendum's parent field (addendum:4) and SD-285
(record:2204, "checked, not accepted") say it was rechecked PASS at `2730ef6c`. Pre-existing, but this round edited
that front matter (adding `amended_by`) and left it. Suggest "rechecked PASS at 2730ef6c; stakeholder acceptance owed".

**N7. The plan status prefix omits two standing facts.** Plan front matter `status` (revision 229 part) names the genesis and
`/4` independence repairs as owed but not the option A build itself or the end 10 build, and drops revision 228's
"both gate ACCEPTs still stopped". The §9 entry states both (plan:7264, :7270-7273). Optional.

**N8. Minor wording.** SD-285 (record:2209-2210) "otherwise a safe summary and a stated limitation (a hit goes to a
Manual §24.2 incident)": per addendum §4.3 (addendum:180-184) a hit refuses the showing rather than showing a summary.
The parenthetical covers it and the wording is the Q38 text's, so no change is needed. Also "/1" (gate-core) and
"`/1`-`/3`" (ruleset) sit side by side in SD-285; the record disambiguates with "`ssds-gate-core/1`", fine.

## The six checks

**1. Item 151 (record:2188-2226).** Faithful to Q37/Q38 (`scratch-l9-2026-11-20/QUESTIONS-2026-11-23.md`) and the
verbatim ask/reply. SD-285 matches the narrowed challenge (addendum:16-34) and option A (addendum §4) and the recheck's
"what the stakeholder would be accepting" (recheck:74-76): it does not lift either ACCEPT stop (record:2212), claims
nothing built (record:2225), and changes no Manual, catalogue or register text (record:2211; addendum:149 "No Stage S
row, register revision, Manual or catalogue text"). "Accepted on the text checked at `75f9c53e` (`claude/c1-detail`)":
`claude/c1-detail` resolves to `75f9c53e`, and `git diff 75f9c53e..HEAD` changes only the addendum's `status` line.
SD-286 matches the Q38 linked defect and recommendation ("no interim boundary") and N1 (recheck:62-64), except B1.
Declining the provisional boundary does not need the security owner's authority, so recheck:76's warning about a
general acceptance is not engaged. SD-287 matches Q37 option A and its reach. Format matches items 149-150 (bold
numbered heading with date, quoted ask, quoted reply, "The decision(s):" bullets, closing "Not built ... No admitted
record changes.").

**2. The four C1 records.** Each of `7B0-SLICE2-C1-{DETAIL-29BA7AD6-CLAUDE,REVIEW-29BA7AD6-CODEX,REPAIR-75F9C53E-CLAUDE,RECHECK-75F9C53E-CODEX}.md`
is byte-identical, from line 2, to its scratch source (`CLAUDE-C1-DETAIL.md`, `CODEX-C1-REVIEW.md`,
`CLAUDE-C1-REPAIR.md`, `CODEX-C1-RECHECK.md`): `tail -n +2 record | cmp - source` exits 0 for all four. The sources had
no trailing whitespace, so nothing was stripped. Each ends in one newline after text (no trailing blank line). Headers
are accurate: draft report at `29ba7ad6`; Codex review NO-PASS at `29ba7ad6` (source heading "NO-PASS — C1 addendum
at `29ba7ad6`"); repair report at `75f9c53e`; Codex recheck PASS at `75f9c53e`.

**3. Front matter.** `yaml.safe_load` of the block between the first two `---` parses for the addendum, the slice 2
detailing and the gate-lift plan. The addendum's status (accepted, SD-285, item 151, text rechecked PASS at `75f9c53e`,
build owed) is accurate; the detailing's `amended_by` is accurate; its `status` is stale (N6).

**4. Plan revision 229 (plan:7255-7284) and the status prefix.** Placed in §9 above revision 228. Records listed
correctly with verdicts; SD bullets match the record (B1 carried at plan:7267). Build order coherent: addendum §4.6
(addendum:200-201) gives the next derivation number to whichever of C1 and end 10 lands second; source has
`DERIVATION_VERSION = "ssds-derivation/24"` (`orchestrator/src/ssds/derivation/history.py:88`), so (1) past `/24`,
then (3) past (1)'s, matches; `PENDING-FOR-END10-BUILD.md:11` ("both change the derivation cache identity") is
consistent; (2) genesis scan as no-cache-change with a stop-and-report rule matches the handoff (line 22). Nothing is
claimed tested that was not: the test and model claims reproduce (checks 5 and 6). N2, N5, N7 apply.

**5. S-43 relabel (`2461c214`).** Same form as S-42's `57de9470` (one reading key `'proposed'` -> `'settled'` in the
case factory, `cases_gl_gate_codes.py:16`), plus docstring/comment wording in `cases_gl_gate_codes.py:1`,
`gate_codes_gl.py:1` and `run_models.py:43`. The model compares `reading` only against wrong-reading names
(`gate_codes_gl.py:19-170`, every `reading ==`/`!=` names a refuted reading; the `'proposed'` default arguments are
never compared), and `run_models.py:320` treats `settled` and `proposed` identically for misses, so the relabel changes
no semantics; only the per-module "proposed" count (run_models.py:329) drops. Ran
`run_models.py` from `qualification/ssds80/models`: exit 0, last line `OK`; "S5 cases_gl_gate_codes: 82 cases; misses
(settled, proposed, provisional) 0; refuted readings not reproduced 0", with no "proposed" count.

**6. Suite and whitespace.** `git diff --check 75f9c53e..HEAD`: clean (exit 0). Full suite: see below.

`python -B -m unittest discover -s tests` from the repo root: "Ran 435 tests", "OK (skipped=3)", exit 0.
The three skips are the remote public-fallback/bootstrap realization tests (protocol 6.2, 6.3, 6.4) that run in CI
or with `SSDP_VALIDATE_PUBLIC_FALLBACK=1`, consistent with the plan's "3 network skips".

## Required answers

- **Material findings:** B1 (SD-286's misstatement of N2 in the record and plan) and notes N1-N8 above. No scientific
  finding.
- **Realized scientific results or gate evidence:** none produced or reviewed as scientific results. I ran the
  existing design-model runner and the protocol unit suite as regression checks of a record round, and reviewed
  records that are decision evidence for the stakeholder; this check is itself review evidence for the round, not gate
  evidence. Examined: the three round commits, the four records against their sources, item 151 against Q37/Q38, the
  addendum, the recheck, the Manual §5.10 (f) text, the PENDING notes and the model code. Not examined: the C1
  probes or their reruns, any implementation of option A, the genesis scan or the `/4` independence repair (none
  exist yet), the end 10 build, Codex's live genesis-scan run, PEM (not activated: a record round with no
  memory-sensitive decision), and the usage-split figures in plan:7275-7277 (not verifiable here).
- **Variants:** one candidate (`1bb65396`) checked; no alternatives evaluated.

Blocker B1; notes N1-N8.

VERDICT: NO-PASS

## Recheck of 848d0c63

Bounded recheck of `git diff 1bb65396 848d0c63` (3 files, +16/-12: the record, the slice 2 detailing front matter,
the gate-lift plan) and its consequences only. Same checker, same clone, read-only.

**Where the commit came from.** `848d0c63` was **not** on `claude/round-229` in the main repository when I fetched:
that branch was still at `1bb65396`, and the object was absent there. I found it, with full hash
`848d0c633d75f01459b98257d5b76b39e8800609` and parent `1bb65396`, in the author's working clone
`/tmp/claude-1000/round-223`. I fetched it from there by hash and reviewed that exact commit. Before relying on this
PASS, the coordinator should move the main repository's `claude/round-229` to `848d0c63` (or fetch it there).

**Dispositions.**
- **B1: closed.** The record's SD-286 (record:2213-2219) no longer has the N2 sentence and now says "The detector and
  its threshold are unchanged (SD-285)", which is consistent with SD-285 (record:2210). The plan's SD-286 bullet
  (plan:7265-7268) now says "the detector unchanged" and gives N2 as a build obligation to pin a high-entropy test
  identity. That matches the recheck's N2 (recheck:66) and addendum §5 ("Each identity used is **bound**",
  addendum:209-212). The plan's gloss "of every C1 fixture" is broader than N2's literal scope (the C1-P0 pair), but
  §5 supports it.
- **N1: closed.** Record:2223-2224 now reads "(SD-229, SD-267; Q37's text cited SD-266, which is RQ-3, in error)", which
  is accurate.
- **N2: closed.** The record and the plan both now say "built and checked before slice 2b" / "before 2b", which matches
  the Q38 recommendation and the plan's build order.
- **N3: closed, with one residual note (R1 below).** Record:2217-2218 now says the §6 (b) sketch is not accepted as
  complete and that the repair's own build and cross-family check qualify it.
- **N4: closed.** Record:2220-2222 now cites §5.10 (f) only for "never independent" and attributes the attestation
  clause to "the Manual's and catalogue's attestation rule" (architecture.md:1960; catalogue:118, :2828, :2879).
- **N5: closed.** Plan:7274-7275 now also names the Core containment failure and the G2-YAML recheck.
- **N6: closed.** The detailing's status now reads "proposed; author detailing, rechecked PASS at 2730ef6c; stakeholder
  acceptance owed".
- **N7: closed.** The plan's status prefix now names the three builds in order and "both gate ACCEPTs still stopped".
  The text after the revision 229 clause ("earlier: ...") is byte-identical to `1bb65396`'s (same SHA-256).
- **N8:** no change, as intended.

**Mechanical checks.**
- `git diff --check 1bb65396..848d0c63`: clean.
- No added line other than the YAML `status` lines is wider than 118 characters.
- `yaml.safe_load` parses the front matter of the addendum, the detailing and the plan.
- The diff touches no model, source or test file, so I did not rerun the models or the suite.

**Residual notes (not blocking).**
- **R1.** SD-286's phrase "comment coverage included" (record:2218) says the build and cross-family check qualify
  comment coverage. Addendum §6 (b) (addendum:279-282) adds that *exempting* comment content would need an explicit
  semantic disposition, not an implementation default. The record does not authorize an exemption, so nothing is
  overclaimed, but a later build should not read "qualify" as licence to exempt comments.
- **R2.** Revision 229's §9 entry does not yet record this check (NO-PASS on `1bb65396`) or the repair `848d0c63`.
  Revision 222 recorded its checks in its entry; consider doing the same when the round closes.

VERDICT: PASS
