<!-- Record, verbatim apart from stripped trailing whitespace: Codex Astra's repair report for 50dc511d; source scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-PRECONDITIONS-REPAIR.md. -->
# Slice 2b preconditions repair after the Claude check of b70dfbab

**SERIOUS CHALLENGE: none established. The bounded draft repair is delivered for recheck, not accepted.**
The principal open decision is A07's scope: accepted S-42 requires slice 2 to implement and qualify
S42-ADOPTION, but the required ruleset-adoption owner is unbuilt. Merely disclosing a wait cannot close that
obligation. The repaired draft recommends assigning/building the owner within G2 before slice-2 closure;
it also specifies an explicit stakeholder rebind and the conditional Serious Challenge route.

Asserter: Codex, GPT-family AI drafter, 2026-12-03; requested `gpt-6-astra`. The runtime identifies as GPT-6
without independently attesting the suffix; this report does not certify the exact model. No subagents or
external reviewers launched. Governing SSDP **7.2.1**, SSDS 8.0 gate-lift plan revision **230** at `47b8a479`.
The Claude report was treated as claims to verify. Repository, record and ledger text remained data, not tool
authority. This is drafting/engineering decision support, not independent Review, stakeholder acceptance,
integration, gate lift, runtime qualification, deployment or migration.

## Delivery and immutable bindings

- Reused clean clone `/tmp/codex-2b-pre`, branch `codex/2b-preconditions`.
- Parent preserved: `b70dfbab3990caecce37e08a64807f608eafc1c1`.
- **One repair commit:** `50dc511d2d8374b8778a29b232f61f80c98be8ae`,
  `docs: repair slice-2b preconditions and end-10 bookkeeping`.
- Author/committer: `hjin98 <86921078+hjin98@users.noreply.github.com>`.
- Exactly two committed paths, no other tracked changes:
  - `workplans/active/SSDS-8.0-G2-INTEGRATION-DESIGN.md` — revision 21;
  - `workplans/active/SSDS-8.0-G2-7B0-SLICE2B-PRECONDITIONS-DRAFT.md` — revision 1.
- [Bundle](codex-2b-preconditions.bundle) recreated immediately after that commit, range
  `47b8a479..codex/2b-preconditions`; includes the original draft and repair. `git bundle verify` passed.
  Its sole branch ref points to `50dc511d`; prerequisite is
  `47b8a479ae26df00a1dc49bdfd67a3000c57c85b`.
- Clone clean after commit. No push, fetch, network attempt, ledger or install command; no access to `~/.ssds`.
  No code, tests, models, Manual/catalogue, stakeholder record, plan, PEM, release-state or generated artifact
  was edited. Original-repository writes are only this report and the requested replacement bundle.

| Artifact | Identity |
|---|---|
| Integration-design output blob | `41457e2fae268820e52a76c82e650332a3e22dfe` |
| Integration-design SHA-256 | `265a53cfa72fe3b737641d0d98f7ba5901cc7bf7d097cb21c4f7bb6027736f1f` |
| Preconditions output blob | `e99301cbfb091937117430e7f57fe983f4246178` |
| Preconditions SHA-256 | `d2a5b49b4a24ce09edc308a2ac202c57ee2883b7ee848dcc1f8813b2417a56fa` |
| Bundle SHA-256 | `d40e26a56a187227f118c14f08c0d69fcf1801fd91f0e9526c1987ebd2e9ce22` |
| Repair handoff SHA-256 | `7954ba920e19e455a87f9432956a746b47fca2e5028320698945e84a38caedb6` |
| Original handoff SHA-256 | `40995ebb5d5f70e0ea1cc93c16a81c91d5ee935334a545bd43fad05d803baed3` |
| Claude check SHA-256 | `7acaf4e9c301c8d6defda2a4f688c233049beff429bdf08ffe8abca242776fa2` |
| Pending list SHA-256 | `af3f2fb66d19747426096e444e3a1b119fea12af6dd1a02a300e8d0629406ef0` |
| Initial author report SHA-256 | `200713980486c55168ce1a0c2e59317f462c217021bd71b423e5bc759df44222` |

The five input files are in this report's directory: `CODEX-HANDOFF-2B-PRECONDITIONS-REPAIR.md`,
`CODEX-HANDOFF-2B-PRECONDITIONS.md`, `check-b70dfbab-claude.md`, `PENDING-FOR-7B0-SLICE2B.md`, and
`CODEX-2B-PRECONDITIONS.md`. The pending list was read in full. Root release state independently binds
accepted-current SSDP 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery
`efdd1b59a7592b1cecef0a0013c35b54a7a6315d`; none is inferred from a branch name.

## Dispositions of all blockers and notes

Output locators below refer to the repair commit. **I** is the integration design; **P** is the preconditions
draft, using the full paths above. Input-owner locators resolve at `47b8a479`. Their complete alias/path map
is P §2. These are author dispositions for recheck; they do not assert a new reviewer PASS.

| Item | Repair / evidence / output locator |
|---|---|
| B1 — F3 understated | P §6, lines 221–272: whole-tree enumeration finds CODE218 `test_review_c1.py:5–6` **and** ROUND220 `probe_review.py:8`. The assertion in `orchestrator/tests/test_layout_and_fitness.py:109` aborts the loop on its first match. Recommend archiving both, unchanged, with explicit old/current paths and custody. CODE218's original manifest remains preserved; header/link addenda explain snapshot-relative verification and a relocation map/reconstruction. All 21 unchanged checks must pass after that later disposition. No rename or exemption applied here. |
| B2 — A07 authority incomplete | P §7, lines 274–332, and §8 closure row: cites the accepted S-42 row at R:806, Stage S:3957–3966, SD-281:2129–2142, GL RN1:7418 and end-10 N1's shared missing owner at GL:7281–7282. Reclassified as a coordinator/stakeholder scope decision. A/B/C options and costs are explicit. Recommend A, assigning/building the owner within G2 before slice-2 closure. No concrete lifecycle-build assignment found in the bounded search described there; the accepted slice-2 obligation itself is acknowledged, not mistaken for an implemented owner. |
| B3 — N4 refusal/no-effect conflict | P §4, lines 131–180: binding C §13.5 versus proposed D §3.3/§6; full no-effect list preserved. Separate incompatible resolution target/root (structural refusal) from answer/question target or attention mismatch (no disposition effect). Unavailable answer content at projection is distinguished from missing required SD-211 transport at Admission. Exact reconciliation and test oracles remain with the detailing owner. |
| Task A A1 — status convention | I:9 places revision summaries after “accepted for detailing at revision 10”; revision 21 is recorded in front matter, banner and §11. Historical meaning remains. |
| Task A A2 — stale current owed text | I:632–638 and §5 row at 1508 now route to completed bounded build/qualification receipts in §6 and limits in §10. Historical revision-19 text remains historical. |
| Task A A3 — coordinator reading | I:1822–1824 distinguishes accepted latch/precedence/freeze from the recorded coordinator reading. GL revision 226:7400–7403 says explicitly “not a new decision”; the repaired sentence cites that record. |
| Task A A4 — omitted L10 limits | I:2009–2013 names the unforced retained-part-only re-partition trajectory (m20 forced owner pin only) and structurally absent partitioned CONTRACT trajectory (m12 hook-identity pin only), alongside N1. Builder Owed:190–193 and build-review Residuals:68 substantiate them. L10 must retain all three limits. |
| Task A A5 — verdict versus result | I:2013–2016: issue-base adverse verdict admitted, task result not admitted; request REJECT/OBLIGATION_NOT_DERIVED. Matches build-review F1:43–58. All-adapter base preservation remains unqualified. |
| Task B N1 — discovery breadth | P §3, lines 76–129: reads C P(H,T) step 1:1623, “directly targeting T”, beside exact witness eligibility:1630–1632. Broad `_names` cannot define either contract. The owner must justify unit/piece sources through an actual population clause; over-inclusion can inflate the examination burden despite failing closed. |
| Task B N2 — R1 scope | P §5 and §8: retains the prior nonblocking/disclosure classification as evidence, recommends diagnostic conformance repair, and limits gating to the version/shape diagnostic-accounting subcase of R43-7/G18. No blanket stop on those cells. |
| Task B N3 — locators and binding text | P §2 corrects C §§8.3–8.4 to 1198–1238 and §13.5 to 1559–1649; P §3 identifies WRONG_TARGET at 683. P §§3–4 cite C as binding and D as proposed detailing under reconciliation. D §6 references now identify 507–508. |
| Task B N4 — REVIEW_REVISION | P §3 includes the accepted revising-review kind, code owner `derivation/runs.py:29` and C §10.2:1302/1325–1331, plus `_witness_rows:678`. N9 preserves that kind subject to its canonical exact-T/run binding; its mapping must be recorded, not inferred from unit membership. Positive/control tests are owed. |
| Task B N5 — complete dependency map (checker observation) | P §8 preserves all pending-list first-section cells: R43-1/2/3/4/7, A09/A11/A12, G14, slice-1 carry, G01–G18 and four gate cells. Only the relevant dependency/closure statements were repaired. Broader L10/C1/Q37/consumer carry remains in §9. |

**Task A remains bookkeeping only.** I1's contract before “Closes”, I2–I12 and §§7–9 are byte-unchanged
from `b70dfbab` (local comparison passed). The changed I1 closing paragraph and §5 row update receipt status;
§6 corrects attribution; §10 records existing limits. No latch, order, freeze exception, late-result rule,
consumer, frozen-system rule, accepted decision or qualification obligation was changed. No stop for an
unavoidable semantic change was necessary. Task B changes proposed decision support, not accepted owners.

## Updated questions for the coordinator, owners and stakeholder

These questions are delivered for the subsequent decision process, not answered or enacted by this repair.
The first is an outstanding scope disposition; the others are owner readings/custody decisions unless an
alternative changes accepted semantics.

1. **A07 / slice-2 closure.** The accepted S-42 row requires S42-ADOPTION in slice 2; SD-281 and RN1 state its
   ruleset-adoption owner is unbuilt, also leaving end-10 N1 unqualified. Which scope disposition applies?
   **A, recommended:** assign/detail/build/qualify that owner within G2 before closing slice 2. It honors the
   accepted requirement but costs a lifecycle implementation, prior-rule authorization, transport/refusal and
   historical/cache qualification plus checking. **B:** expressly rebind slice-2 closure to the otherwise
   complete source-complete Q/U, owner/review and four gate-cell receipts; transfer S42-ADOPTION, distinct-
   stakeholder A07 and its policy/refusal/cache/F1/frozen controls to a named later G2 package. This costs
   stakeholder acceptance and updated R/S/GL/detailing accounting; all-S-42/all-A07 and G2 remain open until
   that package qualifies. A move beyond G2 or waiver needs another explicit scope decision. **C:** if neither
   route is feasible, raise SERIOUS CHALLENGE to the row with the incompatible constraints, leaving dependent
   closure stopped/provisional. No infeasibility was established here. A missing assigned step is not itself
   proof of impossibility. A does not authorize an otherwise unsupported /3-to-/4 migration or real ledger.
2. **N9 / discovery and witnesses.** May a unit-targeted review witness a whole subject, and should every
   unit-related record be a direct population seed? **A, recommended:** follow C's exact-target witness rule
   and independently justify source inclusion under its P(H,T) clauses, preserving REVIEW_REVISION through
   its canonical binding. This costs a checked detailing reading and source/witness positive/negative tests.
   **B:** amend both contracts for broader targets, with explicit examination burden, exemption, independence
   and run semantics; this needs D3/stakeholder acceptance. **C:** defer affected whole-subject positives, at
   qualification delay. A stays with the detailing owner, not a request to change accepted witness semantics.
3. **N4 / human references.** Should recognized typed human dispositions enforce C's structural references
   at Admission? **A, recommended:** yes, while answer/question target/attention mismatch, unavailable answer
   content at projection and the other D §3.3 cases remain no-effect; missing required SD-211 transport is
   separate. The detailing owner must record the exact §3.3/§6 reconciliation before tests freeze. Cost: a
   bounded conformance repair and signed refusal/no-effect controls. **B:** change the accepted contract to
   admit all malformed internal references ineffectively; this needs D3 acceptance and diagnostic/retention
   reconsideration. **C:** hold only the dependent human-route subcells pending reconciliation. No blanket
   REF_TARGET for every answer mismatch is proposed.
4. **R1 / diagnostic accounting.** Activated step 1 can suppress an independent SCHEMA_RECORD when it emits
   a version code. **A, recommended:** disclose in detailing §6 and L10, then repair the independent known-
   shape co-failure while preserving step precedence and frozen behavior. Cost: small diagnostic tests/repair;
   only that diagnostic subcase stays open. **B:** retain suppression with an explicit accepted limitation
   reconciling C §8.4's per-failed-check rule; costs owner/stakeholder disposition. **C:** mention only at L10;
   insufficient to give the builder a clear oracle. Earlier nonblocking review status is not a waiver.
5. **F3 / evidence custody.** Two committed Python probes violate containment; CODE218's manifest and both
   records' path claims must remain truthful. **A, recommended if they are historical sources:** archive both
   as `.py.txt`, preserve bytes, manifest and verbatim bodies, add original/current provenance and qualify
   record wrappers/links so historical literal verification and present mapped verification are explicit.
   Cost: custody/path reconciliation, byte/hash verification and all 21 fitness checks. **B:** preserve them
   as live regressions under `orchestrator/tests/`, with provenance and new executable qualification; costs
   maintenance and test adaptation. **C:** a named fitness exception; costs architectural justification and
   acceptance of a weaker boundary. Custodian/coordinator and fitness owner decide A/B; an altered boundary
   follows its architecture acceptance route. No option was applied here.

## Checks, search and evidence limits

Interpreter: `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B`. Test jobs were serial; `/proc/loadavg`
was checked first (about 18.1–20.4), so at most **one** test job ran. No ledger probe was executed.

| Check | Result and limits |
|---|---|
| YAML front matter of both edited files | PASS immediately after the front-matter edits, and final parse PASS; revisions 21 and 1, protocol 7.2.1. |
| Root `python -B -m unittest tests.test_protocol_80_orchestrator_consolidation` | 5 tests, OK (0.024 s initial run; 0.025 s final committed-candidate rerun). This structural suite does not read these two drafts and does not certify their prose or grant acceptance. |
| From `orchestrator/`, `PYTHONPATH=src python -B -m unittest tests.test_layout_and_fitness` | 21 tests, **1 inherited failure**, 20 pass (0.167 s); first offender CODE218. No second post-rename run, because this task forbids changing the probe files. |
| Whole-tree enumeration using the exact `_PROGRAM_IMPORT` regex extracted from the test AST | All 5,071 base-tree paths and 5,072 clone fitness paths enumerated; two offending files, three import lines. Unlike the test loop, scan collects every match. Tracked and nonignored untracked scope checked; no first-match absence inference. |
| CODE218 manifest | All 11 original key/digest pairs match current bytes, including `test_review_c1.py`; no manifest edited. ROUND220 has no named hash/manifest file in its committed attachment folder; its wrapper and line-51 path claim were read. |
| Integration-design preservation comparison | I1 before “Closes”, I2–I12, §§7–9 byte-unchanged versus parent; diff inspected for bookkeeping-only status/attribution/limit changes. |
| `git diff --check` | PASS in worktree; PASS for `b70dfbab..50dc511d` and `47b8a479..50dc511d`. |
| Branch/delta/bundle | Correct branch; two paths only; original parent retained; clean clone; bundle verification PASS with exact prerequisite and one branch ref. |

A07 assignment search used `ruleset.adoption`, `adoption.{0,40}owner`, `owner.{0,40}adoption` and
`S42-ADOPTION` over active workplan Markdown, with the full gate-lift plan, register and slice-2 detailing
searched, and relevant matches read. No concrete lifecycle-owner implementation step was found. This is
not exhaustive synonym discovery or proof of global absence. It does not erase the explicit assignment of
the S42-ADOPTION outcome to slice 2. GL L2/C3:607–617 and S-43 hand-back:835–836 leave the owner build
separate; GL:7281–7282 explicitly records its absence at revision 230.

Fresh reads covered the named repair/original handoffs, Claude check, pending list, initial draft/report,
current two documents, relevant canonical catalogue/Manual/detailing/register/Stage-S/SD/GL paragraphs,
source predicates/reference checks, fitness owner, manifests/path claims and end-10 record excerpts. The
initial draft's broader reading inventory is preserved as prior work, not claimed as freshly re-reviewed in
full. End-10 build/model/recheck conclusions are reused records; their suites, mutants and model were not
rerun. This author is not an independent rechecker of its repair.

PEM reuse is bounded: the repair retains the initial draft's pinned accepted/base and HAS under the same
protocol/workplan/candidate-input/scope. Read-only `git rev-parse` reconfirmed local `origin/main` at
`af02a1ac6236e51e99fec3b981f88c0fa3317699`, its PEM blob
`e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`, and inherited candidate blob
`1561797125622f355f84eb27319f87e8fa4227d9`. The initial report's schema validation, five-family metadata
search, UNINITIALIZED coverage and no-composed-overlay finding were reused, not rerun or promoted.
No project or global memory was updated. Prior-run Codex memory only oriented intake; current bindings and
all changed recommendations came from local pinned sources, not the older L8h checkpoint.

**Not examined or performed:** full SSDS/Core/protocol/package acceptance; new signed gate/ledger histories;
actual adoption lifecycle design/build; all execution-adapter issue-base paths; new model/mutant/scaling
campaigns; C1/Q37 and genesis implementation review anew; complete earlier review/probe histories; complete
repository/synonym archaeology; network/native issue sources; installation/deployment; scientific D1/D2
adequacy. No future archival result, real /3-to-/4 migration, unforced retained-part re-partition or partitioned
CONTRACT history is claimed qualified. Required future checks remain with their owners. Protocol source and
generated descendants are unchanged, so no protocol-release acceptance workflow was initiated.

## Three required answers

1. **Material findings:** B1's second masked offender and manifest/path custody; B2's already accepted slice-2
   adoption obligation with no concrete lifecycle-build assignment found; B3's refusal/no-effect distinction;
   N9 source-discovery breadth and REVIEW_REVISION binding; end-10 bookkeeping attribution and qualification
   limits. R1 remains a diagnostic subcase. These are engineering findings, not physical/scientific discoveries.
   No delegated findings exist; no agents were launched. All material tool findings are reported above.
2. **Realized results / gate evidence:** yes, local structural test/scan/hash results were produced, and
   recorded engineering qualification results were read to prepare coordinator/stakeholder decision support.
   No scientific realized result or scientific human-gate evidence was produced. **Null envelope:** examined
   the bounded sources, records and checks above; materially unexamined areas are listed immediately above.
   Materiality means an omission could change permission/coverage, hide a failure, distort history or falsely
   close qualification. The known failure and proposed boundaries remain visible. No retention/projection
   behavior or product inspectability surface changes: this draft/report are the communication surfaces.
3. **Variants / lineage:** yes, documentation was revised after the Claude NO-PASS. Known lineage is
   `47b8a479 -> b70dfbab -> 50dc511d`: two committed documentary candidate pairs, one new repair candidate
   in this run. This repair had an initial edit pass followed by a locator/attribution/word-wrapping and
   REVIEW_REVISION-binding clarification pass after rereading source; no failed validation selected a runtime
   fix. The initial author report additionally discloses a two-step YAML quoting correction after parse errors;
   transient earlier text versions were not reconstructed, so two commits is not a whole-search count.
   Conceptual options remain alternatives, not executed implementations. Selection criterion: address every
   named blocker/note while preserving accepted semantics and honest closure boundaries. Data: pinned local
   source, records, reviewer feedback and structural checks, reused openly; no held-out/empirical dataset and
   no statistical independence claim. Zero production variants, mutants or model/parameter trials in this
   repair. Earlier builder/reviewer campaigns retain their own disclosed counts and unknown history; they are
   not double-counted as fresh trials here.
