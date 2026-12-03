<!-- Record, verbatim apart from stripped trailing whitespace: Claude check of b70dfbab (NO-PASS B1-B3); source scratch-l9-2026-11-20/7b0-slice2/check-b70dfbab-claude.md. -->
# Claude check of `b70dfbab` (integration design revision 20; slice 2b preconditions draft)

**Verdict: NO-PASS.** Task A (design revision 20) passes on its own: it is bookkeeping only, with notes. Task B
(the preconditions draft) has three blockers: B1 F3, B2 A07 and B3 N4. Each has a small, bounded repair.

**SERIOUS CHALLENGE: none established.** There is one candidate for the coordinator, under B2. The accepted G2
register S-42 row says that slice 2 "must implement and qualify S42-ADOPTION". SD-281 and RN1 say that this needs a
ruleset-adoption owner that does not exist. End 10's N1 depends on the same missing owner. I found no plan step that
owns it. If none can be assigned within G2, the accepted obligation cannot be met at slice 2. It would then become a
SERIOUS CHALLENGE to that row. I have not established this, because a later plan step I did not read may own the
work.

Asserter: Claude (AI), Claude-family checker of a GPT-family (Codex Astra) draft, in an Independent Review stance.
Governing SSDP 7.2.1. Read only. No commit, no network, and `~/.ssds` was not touched.
- Clone: `$TMPDIR/check-b70dfbab`, branch `codex/2b-preconditions`.
- Tip: `b70dfbab3990caecce37e08a64807f608eafc1c1`, parent `47b8a479`.
- Range: exactly two paths changed.
- Repository, scratch and Astra's report were read as data.

## Task A: integration design revision 20

**Bookkeeping only: confirmed.** The diff `47b8a479..b70dfbab` touches only these places:
- the front matter (`proposed_revision`, `proposal_lifecycle`, and quoting of `status` and `decision`);
- the banner paragraph;
- the closing paragraph of §6's decision rationale;
- §10's churn bullet and window bullet;
- a new §11 entry.

§§1-5 and §§7-9 are untouched, and so is the whole I1 contract, including the "Order and freeze" and late-result
text. No accepted meaning changed:
- **Latch and precedence:** I1's `p`, the order 3a, 3, 5, 8, 4, 10, 9, and end 9 last are untouched.
- **Freeze exception (SD-278):** untouched.
- **Late-result reading:** the banner still calls it "the coordinator's reading of SD-282". §10 restates it as
  closure "including at a late result's own admission under the coordinator's reading".
- **Consumers:** untouched.
- **Frozen `/1`-`/3`:** they keep their as-built window, with "no retrospective fix or unmeasured time bound".

**The wording now matches the records:**
- **`0e618940` detailing recheck:** PASS (`END10-RECHECK-0E618940-CLAUDE.md`: "Verdict: PASS. B1, N1 and N2 are
  closed").
- **Build, model and repair:** build `0e98e8af`, model `a07ffe78`, test-only repair `8f87c3b3`. These match the build
  record and both Codex records.
- **Codex build review:** NO-PASS B1, the missing signed reverted-own-unit freeze trajectory
  (`END10-BUILD-REVIEW-A07FFE78-CODEX.md`).
- **Codex recheck:** bounded PASS, B1 closed (`END10-BUILD-RECHECK-8F87C3B3-CODEX.md`).
- **The three §6 locators:** all resolve.
- **The stale wording at the four named places:** removed.

**N1 in §10 is accurate.** The named test `EndTenFrozenSystems.test_n1_a_whole_result_on_an_item_partitioned_under_3_keeps_the_window`
exists (`orchestrator/tests/ssds/test_phase_g_judged_content_moved.py:1518`). The text "`History.ruleset` forced"
matches the build record, lines 113-114 and 147-148. "No ruleset-adoption owner exists" matches the build record
(Owed) and the Codex review ("It does not qualify a real `/3 -> /4` migration"). The F1 adapter residual matches
the review's F1 section.

**YAML: verified.**
- At `47b8a479` the front matter fails to parse: `ScannerError` at line 8, column 59, inside `status`.
- `decision` also fails when parsed on its own, because of the `: ` inside the plain scalar.
- At `b70dfbab` it parses. The parsed `decision` equals the old raw text exactly.
- The parsed `status` equals the new prefix `"revision 20: end-10 build and qualification bookkeeping only, no
  semantic change; "` followed by the old raw text, byte for byte.
- `tests.test_protocol_80_orchestrator_consolidation`: 5 tests OK. That test does not read this file.

**Revision bookkeeping** follows the file's convention: the `proposed_revision` bump, the bold banner revision line,
and the newest §11 entry first. There is one small difference, in note A1.

### Task A notes (non-blocking)
- **A1.** Earlier revision summaries in `status` follow "accepted for detailing at revision 10;", and revision 19
  never entered `status` at all (it used `proposal_lifecycle`). Revision 20 is placed in front of that phrase. This
  is harmless, but the placement is inconsistent.
- **A2.** Some stale current-tense text remains outside the four places the handoff named. The banner's general
  clause covers it only loosely, because it names "the revision-19 build contract and historical account":
  - I1 "Closes:" (lines 635-637): "The Claude recheck and the separately authorized build's cache, tests, mutants,
    model cases and independent qualification remain owed."
  - The §5 table (line 1508): "accepted end 10, build owed on `/4`".
  - Text near lines 2080 and 2097 inside §11's revision-19 history. That is historical, so it is fine.

  Either name I1 "Closes" and the §5 row in the banner's clause, or add "(built and qualified; §6)" at those two
  places.
- **A3.** §6 now ends: "The accepted latch, precedence, freeze exception, coordinator reading and frozen-system
  semantics are unchanged." "Accepted" can be read as covering the coordinator's reading. The plan (revision 226
  record, line 7400ff) and I1 say that reading is "not a new decision". Suggested wording: "the accepted latch,
  precedence and freeze exception, the coordinator's recorded reading, and frozen-system semantics".
- **A4.** §10 names N1 and the F1 adapter residual and says "L10 must retain this limit". It omits two other
  bounded residuals that both records state:
  - an unforced trajectory in which a retained part's re-partition is the only partition in force (m20 is killed
    only by the forced owner pin; the build's Owed list and the review's "unforced retained-part-only split
    history");
  - a real partitioned `CONTRACT` trajectory, which is structurally absent (m12 is killed by an identity pin only).

  §6's "including" routes the reader to the records, but §10 is the L10 source. Naming these two in one line would
  stop them being dropped at L10.
- **A5.** In §10's F1 sentence, "an agent's late adverse return is admitted at its applicable issue base" is
  slightly loose. In the review's probe, the adverse verdict was admitted, while the request was `REJECT` with
  `OBLIGATION_NOT_DERIVED`. Wording such as "its adverse verdict is admitted (the task result is not)" would be
  exact.

## Task B: slice 2b preconditions draft

### Blockers

**B1. F3 is understated: the containment failure has two offenders, and the second is masked.**
- **Locators:** draft §6 (lines 194-201: "21 tests, 1 failure, exactly this path"); the §6 recommendation (lines
  203-221); §8 "Combined 2b acceptance"; delivery report.
- **Authority:**
  - catalogue §26.2: "every SSDS file lives under `orchestrator/`";
  - `orchestrator/tests/test_layout_and_fitness.py:101-112` (the test loops over tracked files and calls
    `assertIsNone` inside the loop).
- **Observed:**
  - Because the assertion is inside the loop, the test stops at the first match. Every report so far (2a build,
    codes, resume, end-10 build, this draft) names only `CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py`.
  - Scanning all tracked `.py` files outside `orchestrator/` with the test's own `_PROGRAM_IMPORT` regex gives two
    matches:
    - `qualification/ssds80/CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py`;
    - `qualification/ssds80/ROUND220-REVIEW-26E9ED8C-CODEX/probe_review.py` (line 8,
      `from ssds.derivation.writescope import cutover_authorized`; committed in `2d8eed17`, plan revision 221).
  - In a separate throwaway clone, I applied the draft's option A to the first file (`git mv` to `.py.txt`, not
    committed). `tests.test_layout_and_fitness` still fails, 1 of 21, now naming `probe_review.py`.
- **Consequence:**
  - The recommended disposition would not restore containment.
  - "Exactly this path" is an artifact of the test stopping early.
  - The whole history of this item in the pending list undercounts it.
- **Minimal repair:**
  - Restate F3 as every tracked outside-root `.py` file that matches the regex, at least these two.
  - Say that the test reports only the first match. An enumerating check such as `subTest`, or collecting the
    matches before asserting, would expose all of them. Who may change the test is the fitness owner's decision.
  - Extend the disposition to both files, or to a stated class of files.
  - For the rename option, also say what it does to `CODE218-.../SHA256SUMS.json`, whose key is
    `"test_review_c1.py"`. The CODE218 record's header asserts that "its `SHA256SUMS.json` verifies". Editing that
    manifest changes a verbatim record, so a sidecar provenance note is preferable. The ROUND220 folder lists no
    hash manifest, but check its record for path claims.

**B2. A07: the authority read is incomplete. The accepted row assigns S42-ADOPTION to slice 2, and that work
depends on an owner that does not exist.**
- **Locators:** draft §7 (lines 227-252, option B "Separately authorize, detail, build and qualify S42-ADOPTION";
  "This draft neither supplies adoption nor schedules it"); §8's A07 row; delivery report question 5 ("scheduling/
  scope coordination").
- **Authority:**
  - `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md:806`, the accepted S-42 register row (SD-281): "After
    acceptance, slice 2 must implement and qualify S42-ADOPTION … A07 and F1 controls remain mandatory".
  - `GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:3957-3959`: "the existing slice-2 owner may detail/build the
    distinct-stakeholder leg … Its real-owner obligations are: **S42-ADOPTION** …".
  - SD-281 (stakeholder record line 2129ff): "Not built: the adoption-time validator needs a ruleset-adoption owner
    that is not built yet".
  - Gate-lift plan line 7418, RN1: "no ruleset adoption is admitted yet, so S42-ADOPTION needs that owner".
  - The same missing owner is why end 10's N1 is unqualified (integration design §10, line 2007).
- **Observed:** the draft cites only the R lifecycle paragraph ("Only A07's distinct-stakeholder leg waits"). It
  presents S42-ADOPTION as something to "separately authorize" when its owner is "ready". It does not say that:
  - accepted text already places S42-ADOPTION among slice 2's obligations;
  - it depends on a ruleset-adoption owner that no plan step I found owns.
- **Consequence:**
  - The question "stays waiting or can proceed" is answered without the real blocker.
  - The draft's "Combined 2b acceptance … with still-waiting A07 distinctly accounted" may conflict with the row's
    "slice 2 must implement and qualify". The draft does not reconcile them.
- **Minimal repair:**
  - Cite the R row and the Stage S lines.
  - State the dependency on the ruleset-adoption owner, and that it is shared with end-10 N1.
  - Reclassify question 5 as a coordinator or stakeholder scoping decision with these options: (a) assign and
    build a ruleset-adoption owner within G2 so that slice 2 can meet the row; (b) rebind slice 2's closure to
    exclude S42-ADOPTION, with an explicit recorded disposition of that row's obligation; (c) raise a SERIOUS
    CHALLENGE to the row if neither is possible.

**B3. N4: the reading leaves out the cited section's own list of no-effect conditions, and the test list conflicts
with it.**
- **Locators:** draft §4, line 121 ("D §§3.3/6 distinguish malformed references from a well-formed but unauthorized
  proposal and explicitly preserve generic answers …") and lines 142-145 (the receipt list refuses "wrong target"
  and "missing required transport object" with `REF_TARGET`/`REF_OBJECT`).
- **Authority:**
  - Detailing §3.3, human route (`SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md`, lines 312-314): "Duplicate,
    absent, unreadable question objects, **wrong target/attention**, unknown version, **unavailable answer content**
    and generic prose confer no disposition effect."
  - Catalogue §13.5 human content contract: "duplicate/missing/unreadable question objects refusing relief".
  - Against these: D §6's `REF_OBJECT` for a "required retained answer/question object", and C §13.5's "Admission
    accepts only structurally sound references (strictly earlier, no self/future or cross-root replacement)" and
    "Admission checks reference shape, existence, authorization and target compatibility".
- **Observed:** the draft preserves no-relief for missing, duplicate or unreadable *question* joins. It does not
  mention that D §3.3 also places "wrong target/attention" and "unavailable answer content" among the no-effect
  conditions. Its unqualified "wrong target → REF_TARGET" refusal therefore contradicts the section it cites. The
  owner must separate at least two cases:
  - (i) a resolution's target or root is incompatible with its gap or replacement. That is C's "target
    compatibility" and D §6's `REF_TARGET`.
  - (ii) the answer object's target or attention does not match the question. D §3.3 says this has no effect.
- **On the core question:** the reading itself, that Admission checks typed human-disposition references, does
  follow from accepted catalogue text. The C §13.5 paragraph that sets the Admission structural-reference rule
  covers both the review route and "each human resolution to its `ANSWER`". The human Resolutions "have the grammar
  above". So recommendation A is a reading, not a D3 change dressed as one. Only its stated scope and test list
  overreach.
- **Minimal repair:**
  - Quote D §3.3's no-effect list.
  - Split "wrong target" into (i) and (ii).
  - Mark "unavailable answer content", as opposed to an answer `content_ref` object missing at Admission under
    SD-211, as no-effect unless the owner reconciles it otherwise.
  - Leave the exact boundary to the detailing owner as an explicit reconciliation item between D §3.3 and D §6.

### Task B notes (non-blocking)
- **N1. N9: the reading holds.**
  - Catalogue §13.5 requires a witness that is "a … typed result at `T`" of a "subject-triple `REVIEW` … with an
    exact target-bound obligation". The Manual §13.5 review route is "at `T`, on the exact affected subject
    triple".
  - `MissingRecords._names` (`missing_records.py:209-227`) is broader. `_witness_rows` uses it at line 682, with
    `WRONG_TARGET` at line 683.
  - Recommendation A therefore follows from accepted text, and classifying it as the detailing owner's reading is
    right. B would be a D3 change.
  - Caveat: the draft also endorses keeping "broad typed source discovery" (lines 360-362) without reading
    catalogue P(H,T) step 1, "Every admitted record **directly targeting `T`**; each result of a task whose bound
    obligation targets `T`".
  - Broad discovery over-includes. This fails closed, but it raises the examination burden a COMPLETE witness must
    meet beyond the contract. The detailing owner should record a reading for discovery breadth too, and not take
    it from code. That is the draft's own principle.
- **N2. R1 has moved from "disclose" to "a precondition of R43-7 and G18".**
  - The origin (222141FD item 7, BF500BA0 R1) says "acceptable; disclose it".
  - The draft recommends repair. It keeps that verdict as evidence and appeals to C §8.4, "one per failed check,
    grouped by step", which is a fair reading.
  - The classification (an owner conformance repair, or an explicit limitation) is sound. The draft's §8 should
    say that R1 gates only the diagnostic-accounting subcase, as §5 says, so that it is not read as stopping R43-7.
- **N3. Locator precision.**
  - "C §§8.3-8.4 (1198-1230)": §8.4 runs to about 1238.
  - "§13.5 … (1580-1649)": §13.5 starts at 1559, and 1580 is a blank line.
  - "`_witness_rows` … especially 682": correct; the `WRONG_TARGET` is at 683.
  - The section names make all of these resolvable.
  - D is `status: proposed` (stakeholder acceptance owed). The draft acknowledges this in its order step (1). N9
    and N4 should cite C as the binding text and D as the reading under check.
- **N4. Not raised by the draft:** `_witness_rows` accepts `REVIEW_REVISION` as a witness kind. It is plausibly the
  "subject-triple" revising review `REVIEW(s, r)`, but the N9 reading should list the canonical kinds explicitly.
- **N5. §8's map is complete against the list's first section.** It covers:
  - R43-1, R43-2/3/4, R43-7;
  - A09, A11, A12, G14;
  - the slice-1 carried items, G01-G18 and the four §8 gate cells (iv-r T8 and iv-f T9/T24, D1 and D2).

  It is plausible: N9 is tied to positive whole-subject COMPLETE coverage, and N4 to human-disposition variants.
  §9 accounts for every later section of the list (C1/Q37 and genesis receipts, end 10, L10 items, the F1 adapter,
  G2-YAML), and nothing is dropped. F3's scope changes under B1. A07's blocker changes under B2.

## What I ran
Load was about 18.7-19.0 throughout, and at most one job ran at a time. Interpreter
`/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`.
- YAML parse of the integration design's front matter at `47b8a479` (fails) and at `b70dfbab` (parses), with an
  exact comparison of the parsed values against the old raw text. YAML parse of the draft's front matter (parses).
- `tests.test_protocol_80_orchestrator_consolidation` from the clone root: 5 tests OK.
- `git diff --check 47b8a479..b70dfbab`: clean. The diff stat shows exactly two paths.
- A regex scan of tracked `.py` files outside `orchestrator/`: two matches.
- In a separate throwaway clone (`$TMPDIR/f3-probe`): `tests.test_layout_and_fitness` from `orchestrator/` with
  `PYTHONPATH=src`, at `b70dfbab`, gave 21 tests, 1 failure (`test_review_c1.py`). After an uncommitted `git mv` of
  that file to `.py.txt`, it gave 21 tests, 1 failure (`probe_review.py`).
- Source reading:
  - the full diff;
  - the end-10 records (detailing recheck, build, review, recheck);
  - catalogue §§8.4, 13.5 and 26.2;
  - Manual §13.5 (review and human routes);
  - detailing §§3.2, 3.3 and 6;
  - `missing_records.py` (`_names`, discovery, `_witness_rows`, `human_content`, `reference_codes`);
  - `admission/engine.py:1285-1320`;
  - `ledger/evolution.py` (`record_version_code`);
  - the R S-42 row and lifecycle paragraph;
  - the Stage S S-42 lines;
  - SD-281 and SD-284;
  - the origins (8869D265 N4/N9, BF500BA0 R1, 222141FD items 5-7);
  - the handoff, the pending list and Astra's report.

## What I did not examine
- No execution of N9, N4 or R1 trajectories. R1's behavior was taken from BF500BA0 and the code.
- Whether a ruleset-adoption owner is assigned anywhere beyond my searches of `workplans/active` and the Stage S
  file.
- The ROUND220 folder: its nine files include no hash manifest, but I did not check its record's text for path
  claims.
- Astra's PEM extraction and HAS. Not rerun; I read them as claims.
- Full SSDS, Core and protocol suites.
- End-10 production code, which was outside task A's claim.
- Whether the Manual's text implies anything for N9 beyond §13.5.
- Lines of the integration design outside the diff, except the stale-wording search in A2.

## Required answers
1. **Material findings:** B1, a second containment offender masked by the test stopping early, so F3's recommended
   disposition would not restore containment. B2, A07's real dependency on an unowned ruleset-adoption owner, with
   accepted text assigning S42-ADOPTION to slice 2; this is a candidate SERIOUS CHALLENGE that I have not
   established. B3, N4's test list conflicts with D §3.3's no-effect list. Notes A1-A5 and N1-N5. No scientific
   finding. No agents were launched. The only tools were local reads and the runs listed above.
2. **Realized results / gate evidence:** this work reviewed recorded engineering qualification results and ran
   local structural checks (YAML parses, the consolidation test, the containment test before and after a scratch
   rename). It produced no scientific realized result and no scientific gate evidence. It is engineering review
   evidence for the coordinator. Null envelope: examined and not examined as listed above. Materiality basis: could
   an omission or misstatement lead a later owner to an unsupported closure, a hidden failing check, or an accepted
   meaning silently changed? No product retention or projection change. The only write is this report.
3. **Variants:** one fixed candidate. In the F3 probe I compared two repository states (as committed, and with the
   one-file rename) to test the draft's option A. That is a single diagnostic counterfactual chosen to falsify the
   draft's claim. It used synthetic repository data only, with no held-out data. No production, model or parameter
   variants. No repairs or post-result changes were made by me.
