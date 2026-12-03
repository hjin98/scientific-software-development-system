---
kind: ssds-shadow-design
design_id: SSDS-8.0-G2-7B0-SLICE2B-PRECONDITIONS-DRAFT
protocol_version: 7.2.1
target_system_version: 8.0.0
proposed_revision: 1
status: proposed; Claude-family recheck PASS at 50dc511d; section 7 decided B (SD-288); sections 3 to 6 decided A (SD-289 to SD-292), consumed by the slice 2 detailing section 12
base_commit: 47b8a479ae26df00a1dc49bdfd67a3000c57c85b
governing_workplan: workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md (revision 230)
implementation_authority: none granted by this draft
---

# Slice 2b preconditions for source-complete ordinary gates

## 1. Disposition, reader and boundary

**SERIOUS CHALLENGE: none established; A07's closure scope is unresolved.** Accepted S-42 assigns
S42-ADOPTION to slice 2, but its ruleset-adoption owner is unbuilt (§7). A wait permits independent progress,
not combined slice-2 closure. The coordinator/stakeholder must assign that owner within G2 or explicitly
rebind the accepted closure obligation; if neither is feasible, route a SERIOUS CHALLENGE to the S-42 row.
The missing implementation alone does not establish that the accepted contract is unrealizable.

**Proposed decisions:** reconcile exact-T source discovery and witness eligibility (N9); distinguish Admission
reference refusals from ineffective human-answer joins (N4); disclose R1 and prefer repair of its diagnostic
subcase; archive both F3 probes with honest manifest/path provenance; assign and qualify the adoption owner
within G2 to satisfy the existing S-42 obligation. None is applied here. N9/N4 need the detailing owner's
recorded reading; F3 blocks assembled fitness closure; A07 blocks unqualified slice-2 closure while its scope
is unresolved. The accepted SC-7B0S2-C1 disposition remains SD-285/286; wider SC-GP-R1/source-producer
qualification is neither reopened nor silently closed.

Intended readers: slice-2 detailing/build owner, coordinator, independent checker and stakeholder. A gate's
**Q** is QUALIFIED acceptance (support at most `P`, no GATE discharge); **U** is UNQUALIFIED acceptance
(capable of `T`/discharge only when all required terms hold). **T** below, when an object, means the exact
subject triple `(subject, scope_id, revision)`, not the support truth value `T`. A **coverage witness** is an
eligible typed result asserting examined sources; it does not by itself authorize clearance of a gap.
The binding meanings remain M/C §13.5; D §§3–5 below are proposed detailing, not independent authority.

Asserter: Codex, GPT-family AI drafter; requested model `gpt-6-astra`. This runtime identifies as GPT-6 and
exposes no independently attested suffix; exact model identity is not certified. No agents were launched.
Governing SSDP **7.2.1**. This is decision support for two bounded D3 documentation tasks, not independent
Review, acceptance, a gate lift, implementation authorization or runtime qualification. No D1/D2 change.
Only the integration-design bookkeeping and this draft are changed in the isolated clone. No production code,
tests, models, Manual/catalogue, stakeholder record, gate-lift plan, PEM or release state is edited. No network,
ledger or install command, push, production exposure or migration is performed.

## 2. Exact reading basis

Unchanged input-owner locators below resolve at
`47b8a479ae26df00a1dc49bdfd67a3000c57c85b` in
`/home/samjin/agent-skills/scientific-software-development-system`; use `git show <commit>:<path>`.
Section/function names supplement line locators at this base. The release-state file independently binds
accepted-current SSDP 7.2.1, public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery
`efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. These are input bindings, not new release declarations. References to the repaired integration-design
revision 21 resolve at the repair commit, not this input base. The table preserves the initial draft's reading
inventory; the repair report distinguishes fresh reads/checks from reused evidence.

| Alias | Exact path and locators read |
|---|---|
| M | `orchestrator/docs/ssds-8.0-architecture.md`: §13.5 A14 review/human routes; §8.3/8.4 admission; §5.10 independence; §16.6 gate distinction as imported by D |
| C | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md`: §§8.3–8.4 (1198–1238), §§26.2–26.3; §13.5 grammar, population, witness kinds and human content contract (1559–1649), A16 stakeholder designation |
| D | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md`: §§1, 3.1–3.3, 4–10, A01–A12, G01–G18, slice-1 N1–N7 and §8's individual consumer cells; original base `e5383ffe` remains historical, not the current build identity |
| R | `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`: revision-15 S-42 row and lifecycle (792–817), revision-16 S-43 rows (818–835), §5.6; accepted SD-281/284 overrides their retained proposal-era status prose |
| S | `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md`: batch 15 R42-1–R42-9 and S42-ADOPTION boundary table; batch 16 R43-1–R43-8, especially R43-5/6/7/8 and the SD-281 narrowing |
| SD | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`: items 148–151, SD-280–287; SD-144 for the PEM publication |
| GL | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md`: revision 230, “the three builds owed before 2b”, 7261–7289; L10; P1/SD-144 memory binding |
| Reviews | `qualification/ssds80/7B0-SLICE2A-REVIEW-8869D265-CLAUDE.md`: N4, N9; `7B0-SLICE2A-RECHECK-BF500BA0-CLAUDE.md`: R1/R2; `7B0-SLICE2A-RECHECK-222141FD-CLAUDE.md`: “Additions” items 1–7 and overall PASS scope |
| C1/Q37 | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md`: disposition and §4 transport; `qualification/ssds80/7B0-SLICE2-C1Q37-REVIEW-14E4514E-CODEX.md`: §§1–4 findings, N2 and coverage limits; read with SD-285–287 and GL revision 230 |
| End 10 | `qualification/ssds80/END10-RECHECK-0E618940-CLAUDE.md`; `END10-BUILD-8F87C3B3-CLAUDE.md`; `END10-BUILD-REVIEW-A07FFE78-CODEX.md`; `END10-BUILD-RECHECK-8F87C3B3-CODEX.md` (all in the same directory): detailing PASS, build/model, NO-PASS B1, bounded B1 PASS, N1/F1 limits |

Task-local source in the original repository, read in full:
`scratch-l9-2026-11-20/7b0-slice2/PENDING-FOR-7B0-SLICE2B.md`, including every dated update through revision
230. The delivery report binds its SHA-256 and the handoff's. Its earlier outstanding C1/Q37/end-10 statements
are read with the later decisions and receipts, not treated as new instructions. Code is behavioral evidence,
not a way to select authority by file order. No later workplan supersession is inferred from a file title.

## 3. N9 — exact witness target and independently justified source discovery

**Question.** May a REVIEW bound only to a unit inside T count as a coverage witness for the whole T?

**Authority and observation.** Binding C §13.5 (1620–1634) distinguishes P(H,T) from witness eligibility.
Population step 1 says “Every admitted record directly targeting `T`; each result of a task whose bound
obligation targets `T`”, plus required-evidence records and explicit recursive basis dependencies. Steps 2–4
separately add exact-T gaps/resolutions, directed predecessor/identity carry and encountered reports. Unit
membership alone is not this direct-target rule. The owner must reconcile any unit/piece inclusion with a
specific population clause, rather than inherit `_names` as authority. Over-inclusion may fail closed yet
increase the examination burden beyond the contract; it is not automatically harmless.

The witness rule requires a current, acting, conformant typed result at exact T of INVESTIGATE, subject-triple
REVIEW, or REVALIDATE of such a task under its original contract. C §10.2's revising `REVIEW(s, r)` (1302,
1325–1331) is represented by `REVIEW_REVISION` (`derivation/runs.py:29`); `_witness_rows` accepts that kind
at `missing_records.py:678` too. It remains eligible under the subject-triple rule only with the exact bound
T and all currentness, independence, conformance and native D1/D2 run checks. N9 does not remove this
accepted revising-review kind: the owner must record how its canonical subject/revision/run binding resolves
to exact T, without substituting the broad unit predicate or inventing missing scope from the current view.
This is not permission for a
transformation or partial-target review to witness the whole subject. D §3.2 (275–283) is the proposed reading
under check, not the binding source; M §13.5 independently requires the exact affected triple for relief.

`orchestrator/src/ssds/derivation/missing_records.py:209–227` (`_names`) admits exact/nested targets,
subject/revision without scope, and unit/scope/piece/claim matches. `_witness_rows` (660–711) uses it after
unwrapping REVALIDATE (682; `WRONG_TARGET` at 683). Discovery also uses it and `_piece_names` (360–362).
This source observation does not claim a newly executed unauthorized U discharge.

**Options.** (A) Read discovery against each of C's population clauses and witness eligibility against its
separate exact-T contract; retain every justified source and exclude unjustified unit-only direct seeds.
(B) Broaden both population and witness contracts to the present predicate with explicit coverage,
independence, exemption and run semantics. (C) Defer dependent whole-subject positive claims. B costs a D3
amendment and accepted changed examination burden/permission; C costs delayed qualification.

**Recommendation: A.** It preserves the accepted population and exact-task boundary. A partial-target result
can still be a source if it enters by an explicit gap, basis or carry route; being a source never makes it an
eligible witness. Normalize only canonical wrappers, never infer a missing scope/revision as permission.
Union examined populations only after each witness meets its own exact obligation/contract criteria.
REVALIDATE inherits its original eligible kind/target and all applicable checks.

**Decision owner.** Detailing owner's conformance reading, checked before build; no new stakeholder acceptance
is needed to preserve C's exact-target requirement. B needs an explicit D3 amendment and its acceptance route,
including the stakeholder where assigned. If A proves impossible for an already-required canonical task kind,
stop at that conflict rather than silently substituting a convenient predicate.

**2b build/test receipt owed.** Pair an actually issued exact-T review/result with a real unit/partial target
negative, plus wrong scope/revision, transformation review, exact-T `REVIEW_REVISION` and
REVALIDATE-origin controls. Pair unit-only direct-seed exclusion with explicit-gap/basis/carry inclusion and
retain every C step 1–4 source; the detailing owner must settle that discovery reading before these oracles
freeze. Check S3 witness eligibility, empty exemption for the ineligible result, continued visibility of
contract-required sources/roots, and a signed ordinary U refused for coverage with otherwise admissible basis. An exact-T COMPLETE control can discharge only with
all other terms satisfied; two eligible witnesses can still union their examinations. Preserve native D1/D2 run
checks and Q's P cap. Removing only the exact-target restriction must break the negative at its real owner.
Rebind source/core/derivation cache identity if the projection changes; do not silently reuse old showing bytes.

## 4. N4 — malformed references versus ineffective authority

**Question.** Should Admission refuse a recognized typed human disposition containing missing/invalid internal
references, or admit the answer and leave the disposition ineffective?

**Authority and observation.** C §13.5's Resolution grammar and following paragraphs require admitted evidence,
strictly earlier roots/replacements, no self/future/cross-root replacement, and Admission checks of shape,
existence and target compatibility. Its human content contract applies the same Resolution grammar to the
ANSWER. C is binding; D §§3.3/6 are proposed readings whose boundary must be reconciled. D §3.3
(312–314) says duplicate/absent/unreadable question objects, wrong target/attention, unknown version,
unavailable answer content and generic prose confer no disposition effect. D §6 (507–508) separately maps
incompatible resolution references to REF_TARGET and missing required transport objects to REF_OBJECT.
A resolution's target/root incompatible with its gap or replacement is a structural refusal; an answer whose
target/attention fails its question join gives no relief. “Wrong target” cannot stand for both. Unavailable
answer content at projection likewise gives no effect; a missing required answer `content_ref` transport
object at Admission under SD-211 is a different boundary. At this base `missing_records.reference_codes`
(82 onward) starts with `inventory(record)`, which reads TASK_RESULT only; `admission/engine.py:1316–1318`
calls it only for schema-2 TASK_RESULT. `human_content` (63–79) performs the retained question/attention/target
join for derivation; it does not add equivalent Admission validation of the answer's inner references.
Ordinary envelope/content-ref checks still exist. Origin N4 and the final recheck's item 5 name this gap.

**Options.** (A) Enforce the shared reference contract at Admission for recognized typed human dispositions,
retaining ordinary generic-answer and well-formed/no-authority behavior. (B) Explicitly change the contract to
make every internal failure an admitted but ineffective proposal. (C) Wait on the human-disposition subcells
while unaffected review-route work proceeds.

**Recommendation: A.** Fail-closed ineffectiveness protects relief but does not satisfy the separately owned
refusal/diagnostic contract. Reuse one typed-reference validator where equivalent; do not turn arbitrary ANSWER
prose or historical unavailable source evidence into new refusals. In particular, “no typed question object”
and “recognized typed answer cites an absent evidence record” are different cases. Preserve SD-211 transport,
existing own-checks, retention and D §3.3's full no-effect list above.

**Decision owner.** The detailing owner explicitly reconciles D §3.3 with D §6 against binding C §13.5,
recording the exact refusal/no-effect and projection-versus-transport boundary before the builder freezes
oracles. No new semantic stakeholder decision is needed for A if that reconciliation preserves C; any
unreconciled material conflict returns to D3, not a guessed refusal code. B requires the D3 owner to amend
or explicitly accept a bounded departure from the current Admission contract; the 2a PASS did not do that.

**2b build/test receipt owed, subject to that recorded reconciliation.** Signed recognized typed ANSWERs
through ordinary Admission: absent evidence/root, nonexistent local entry, self/future/cross-root replacement,
and a resolution target/root incompatible with the referenced gap/replacement. Assert REF_RECORD/REF_TARGET
(or the exact-target reference code) at the actual failure, retained refusal bytes and never-lost controls.
Separately test SD-211's required answer `content_ref` absent/digest-mismatched object as REF_OBJECT at transport.
Contrast an otherwise admissible answer with a target/attention that does not match its question: no disposition
effect, not a new REF_TARGET merely for that mismatch. Existing ordinary Admission checks still apply.
Also preserve duplicate/absent/unreadable question, unknown version, unavailable answer-content and generic-prose
no-effect cases; distinguish later projection unavailability from a missing required object at submission.
Pair valid references/ineligible actor (no relief), historical missing source evidence (display unavailable),
and an earlier valid independent owner ANSWER clearing only listed roots at T. No blanket refusal for every
ineffective disposition. Re-run A06–A09 replacement/carry/withdrawal and changed-population showing/replay checks.

## 5. R1 — disclose diagnostic suppression and resolve it at its owner

**Question.** Where should the activated step-1 suppression of a co-occurring SCHEMA_RECORD be recorded, and
should it remain or be repaired?

**Authority and observation.** D §3.1/§6 maps unsupported integer record versions on activated schema-2 `/4`
to SCHEMA_UNSUPPORTED, malformed discriminator/shape to SCHEMA_RECORD, and freezes old behavior. C §8.4 says
one code per failed check, grouped by step. S R43-7 preserves distinct reached failures and earlier-step precedence;
it gives no general license to drop already-computed grammar failures. `ledger/evolution.py:116–129`
(`record_version_code`) selects the version code. `admission/engine.py:1293–1297` filters **every** SCHEMA_RECORD
from `record_problems` when that code exists, then prefixes it. Thus schema 1 plus an unrelated unknown field
on activated schema 2 yields only SCHEMA_UNSUPPORTED; bounds/secrets are retained. Missing/non-integer version
still yields SCHEMA_RECORD. Frozen schema-1 paths use their original full diagnostics. The BF500BA0 recheck R1
explicitly calls this nonblocking because D §6 is silent on co-reporting; the 222141FD recheck carries disclosure.
That bounded review classification is preserved as evidence, not promoted into an amendment of C §8.4.

**Options.** (A) Disclose in D §6 and L10, then repair loss of independently applicable shape diagnostics while
keeping the version refusal and never inventing checks for an unreadable unknown grammar. (B) Retain the current
precedence, with an explicit owner reading/accepted limitation that resolves C §8.4's all-failed-check wording.
(C) Put it only in L10 without resolving the detailing contract. C is insufficient for a builder's code oracle.

**Recommendation: A.** The concrete counterexample uses a known closed shape with an extra field; no speculative
future-schema interpretation is needed. Separate version mismatch from other independently detected schema
violations, rather than mechanically retaining a duplicate version error as SCHEMA_RECORD. Keep refusal at step
1; do not force later checks to run. D §6 should specify the intended discriminator and co-reporting boundary;
L10 should state actual behavior, affected version interval, repair identity if any, and unchanged historical
receipts. This draft supplies that proposed disclosure but does not edit D or L10 or declare R1 repaired.

**Decision owner.** Admission/detailing owner can accept a conformance repair within existing codes. If B is
chosen as a continued departure, route its explicit limitation/acceptance to the stakeholder and D3 owner;
passing the earlier review alone cannot waive an applicable reporting obligation. This is a D4 diagnostic
mismatch/reading question, not evidence that the accepted authority itself is unrealizable.

**2b tests and scope.** On activated `/4`, pair version-only, shape-only, combined version+independent shape,
and bounds/secret co-failures; assert codes and retained refusal scope, not just refusal. Pair pre-activation
`/4` and `/1`–`/3` with unchanged bytes/codes and keep exact replay historical. No new code, salvage shortcut,
merit classification or schema-1 rewrite. This blocks unqualified closure of R1's diagnostic subcase until its
reading/disposition is recorded; it does not prevent independently reached step-7 tests from being developed.

## 6. F3 — preserve the review record while restoring containment

**Question.** How should all committed review probes importing SSDS outside `orchestrator/` be retained
without weakening containment or falsifying the historical record's path/hash claims?

**Authority and observation.** C §§26.2–26.3 (especially 2491) owns containment. The executable check is
`orchestrator/tests/test_layout_and_fitness.py:101–112`,
`ContainmentTests.test_python_outside_containment_does_not_host_or_import_orchestrator_code`.
Its assertion is inside the file loop: it reports only the first match. A whole-tree enumeration with its exact
`_PROGRAM_IMPORT` regex at `47b8a479` and on this clone finds **two offending files**:

- `qualification/ssds80/CODE218-REVIEW-CADA46D9-D6FDC743-CODEX/test_review_c1.py:5–6`;
- `qualification/ssds80/ROUND220-REVIEW-26E9ED8C-CODEX/probe_review.py:8`.

The check's `_tracked_files` helper (38–46) includes tracked and nonignored untracked paths; both populations
were enumerated, not only the first reported failure. The fresh repair-run result is 21 checks, one inherited failure and 20 passes;
that one failure masks the second offender. Renaming only CODE218 cannot restore all 21. The full SSDS runner
not selecting this module supplies no containment evidence.

CODE218's `SHA256SUMS.json:8` is keyed by `test_review_c1.py` (digest
`865d05b54a75f8a06c4def70b2b28fc694f2f92ebd9336a0950fddbdaae55ee3`); all 11 entries currently verify.
The sibling record's header (line 1) says its files were copied unchanged and the manifest verifies; its line 66
links that original name. ROUND220 has no hash manifest in its committed folder, but its record header maps
`review-codex/<file>` to that folder, and line 51 names `review-codex/probe_review.py`. Both path claims need
an explicit current archival route; neither can be ignored as merely historical prose.

**Options.** (A) Archive **both** as `.py.txt` evidence attachments, byte for byte, with original commit/path/blob
and current-path provenance. (B) Relocate both as executable regressions under `orchestrator/tests/`, preserve
provenance and qualify their selected live behavior. (C) Add a narrow named fitness exemption. B costs runtime
maintenance and fresh regression qualification; C costs architectural justification/acceptance of an exception
and weakens the current no-outside-import rule. A costs explicit custody/path reconciliation without changing
that rule.

**Recommendation: A**, after the evidence custodian confirms these are retained probe sources, not promised
live regressions; otherwise B. Archive both offending files and scan the whole resulting tree again. Preserve
the original CODE218 manifest and verbatim review bodies. Add a separate provenance sidecar mapping each old
path/key to its new attachment and original blob/digest. Qualify the current record wrappers/headers and links
with that sidecar: the original “manifest verifies” claim applies literally to the pinned historical snapshot;
current attachments verify the same digests through the explicit relocation map. Reconstruct original names in
a deliberately isolated reproduction workspace when checking the unchanged manifest. A bare rename plus an
unchanged present-day verification claim is insufficient; silently replacing the key would rewrite the retained
manifest. ROUND220 needs the same old/current route note and byte check even without a manifest. No historical
result or raw log is rewritten, and no `.py` shim remains outside containment. Future executions are new receipts.

**Decision owner and acceptance.** Evidence custodian/coordinator plus containment/fitness owner approve the
archival classification and wrapper/sidecar changes. A checker verifies original/current bytes, the preserved
manifest through the explicit map or reconstruction, and both path routes. A fitness-owner improvement to
collect all failures or use `subTest` would prevent masking, but is optional and outside this task.
**No disposition is applied here.** With both offenders archived there are no remaining matches in the
observed population; all 21 unchanged checks must then be rerun on the assembled candidate before a PASS claim.
That expectation is not an executed post-archive result. If B is chosen, qualify both relocated regressions too.
F3 blocks assembled acceptance, not development of independent gate cells.

## 7. A07 — accepted designation, unbuilt adoption owner

**Decided: option B (SD-288, record item 152).** S42-ADOPTION and its controls move to the gate-lift plan's L9h. The text
below is the question as put, recommendation included; the same decision answers §1, §8 and §9 where they leave it open.

**Question for the coordinator/stakeholder.** How will slice 2 satisfy its already accepted S42-ADOPTION
obligation when the required ruleset-adoption owner is unbuilt? This is a **scoping decision, not scheduling**.

**Accepted authority and missing dependency.** R's S-42 register row (806, accepted by SD-281) says slice 2
“must implement and qualify S42-ADOPTION”; S's register hand-back (3957–3966) assigns it to the existing
slice-2 owner, together with actual policy parse/adoption, historical readers, A07 and F1 controls. R's lifecycle
(815–817) permits owner/review legs and unrelated work to proceed while the distinct-stakeholder leg waits;
it does not waive the row's closure obligation. SD-281 (2129–2142) explicitly says the adoption-time validator
needs a ruleset-adoption owner not built yet. GL revision 225's RN1 (7418) reiterates that no ruleset adoption
is admitted. GL revision 230 (7281–7282) and integration-design §10 disclose the same missing owner for end-10
N1's real `/3` -> `/4` trajectory. A forced ruleset/policy control cannot close either real-owner claim.

SD-280/281 and C §13.5 A16 already accept the optional unique exact-human-id stakeholder list: absent/empty
means none, no wildcard/implicit trust, independent owner separately eligible, holder-only insufficient, no
authorship exception, policy at evaluated head only. SD-284/R's S-43 row (831) narrows SCHEMA_POLICY to the
supported `/4` adoption's reconstructed target-policy grammar check; `/1`–`/3` still refuse the key even empty
and preserve prior policy using their existing refusal boundary. Reserving the code does not enable adoption.

**Assignment search.** At the pinned base I searched the full GL and R and the slice-2 detailing for
`RULESET_ADOPTION`, ruleset-adoption/adoption-owner and `S42-ADOPTION`, and searched active workplans for
related assignments. No concrete step assigning the missing lifecycle-owner build was found. The S-42 row/S
assign the outcome to slice 2, not an already built owner. GL L2/C3 (607–617) explicitly leaves `admit_lifecycle`
as separate later work; R's S-43 hand-back (835–836) keeps the owner build separate; GL L8i (6766) leaves
existing-ledger upgrades with that owner. This is a bounded search, not proof that no differently named
assignment could exist. The coordinator should bind any such assignment if known, rather than infer it here.

**Options and cost.**

- **A — assign and build the ruleset-adoption owner within G2.** Bind a named lifecycle-owner work package,
  its accepted detailing/authorization and real-owner tests before closing slice 2. This meets the existing row
  without waiving it. Cost: substantive lifecycle implementation, prior-ruleset authorization, transport/refusal
  retention, historical/cold/restart qualification and cross-family checking; dependent closure waits. Shared
  machinery may enable N1 testing, but N1's `/3` -> `/4` transition needs its own supported-transition authority
  and receipt; A does not silently authorize migration or a live-ledger operation.
- **B — explicitly rebind slice-2 closure.** Obtain a recorded disposition of R: close only the remaining
  source-complete Q/U, owner/review-route and four gate-cell receipts with their full checks; move S42-ADOPTION,
  the distinct-stakeholder A07 leg and associated policy/refusal/cache/F1/frozen-system receipts to a named
  later G2 lifecycle work package with an owner and acceptance boundary. Keep all-S-42/all-A07 and overall G2
  closure open until that package qualifies. N1 remains a separately tracked dependent trajectory. Cost:
  stakeholder acceptance of the changed slice obligation, revised R/S/GL/detailing dependency accounting and
  delayed capability. Moving it beyond G2 or waiving it would need a further explicit scope decision.
- **C — raise SERIOUS CHALLENGE to R's S-42 closure row.** If neither a supported owner nor an accepted
  rebind is feasible, document the incompatible constraints/failed assignment and route to its D3/stakeholder
  owner. Cost: dependent closure stays provisional/stopped pending adjudication; independent cells may proceed.

**Recommendation: A.** The accepted row already requires the capability and no infeasibility has been shown.
Assigning its missing owner preserves that decision and avoids silently shrinking closure. Choose B only by
explicit stakeholder disposition if the lifecycle scope is inappropriate for slice 2; a “waiting” label alone
is not B. This recommendation commissions no implementation in this documentation task and selects no owner
on the coordinator's behalf. C is conditional, not a newly established contradiction.

**Receipt under A (or B's later package).** Qualify supported lifecycle operation, reconstructed target policy
under prior rules, before-effect refusal and diagnostic carrier, prior-policy preservation, `/1`–`/3`
empty/nonempty-key refusals and mixed-history/cold/restart caches. Then ordinary signed question and earlier
separate ANSWER must prove exact target/domain/roots, policy removal, unknown/revoked actor, owner/list/holder
and dual-role combinations, non-authorship of subject/gap asserter, evidence, acting/currentness and conflicts;
retain A07 negatives and F1 controls. Existing owner/review receipts never become distinct-stakeholder receipts.

## 8. Cell dependencies and recommended order

N9 affects permission to use witnesses for whole-subject COMPLETE coverage. N4 affects human-disposition
histories, not every review-based fixture. R1 affects step-1 diagnostic accounting, not the availability of all
step-7 owners. F3 is a common assembled-fitness blocker. A07's execution dependency is local to distinct-
stakeholder histories, but the accepted S-42 row also makes its disposition material to combined slice-2 closure.
These distinctions preserve every mandatory cell without promoting a local diagnostic into a universal stop.

| Pending-list cell | Preconditions and receipt still owed |
|---|---|
| R43-1 REF_GATE_SHOWING via ordinary signed ACCEPT | Freeze N9 witness meaning and N4 where human dispositions are in the showing. Reach step 2 after valid H0 reconstruction, then source/evidence drift; unrelated append and freshly prepared control. C1's accepted transport is the baseline. |
| R43-2/3/4 reached step 7 | N9 for positive COMPLETE controls; N4 for human-cleared roots. Each exclusion alone and combinations, admissible bases that avoid masking by STALE_BASIS, distinct source attribution and retained refusal entries. No direct Legality-only closure. |
| R43-7 precedence | R1 disposition for version/shape diagnostic subcase; N4 reference failures for human-route case; N9 for clean U control. Preserve reached-step co-reporting, earlier-failure stops, non-merit/F35 and independent salvage. |
| A09 positive U controls | N9; N4 only for human-disposition variants. All five classes, reclassification/carry/conflict controls with evidence and coverage independently clear; Support/Workflow observe actual U effects. No distinct-stakeholder prerequisite for owner/review route. |
| A11 fresh U / fresh Q | N9, N4 if human-disposition change. Old signed core refused REF_GATE_SHOWING; fresh U excluded as applicable, fresh Q admitted at most P; unchanged-source control and old admitted U not retroactively revoked. |
| A12 pending old-version core | Bind actual assembled derivation version after all semantic repairs; authentic previously prepared pending core refused REF_OBJECT at H0 reconstruction, fresh core control; exact old admitted history unchanged. N9/N4 can cause a version/projection change; neither substitutes for this test. |
| G14 positive histories | N9 and N4 where used; real Q/U and human-disposition histories through cold/checkpoint replay, equality of bytes/source/run/term/answered/discharge/veto/inspector. Bind final assembled version. |
| Slice-1 carried items, D §7 N1–N7 | Retain individual 2a receipts for N1 final-salvage sole guard and N2 frozen readiness; do not assume suite PASS proves them. N3 existence/old REJECT, N4 executable brief outcomes, N5 preview rejection, N6 measured fixture cost/retention, N7 real prepare/minimum and unchanged secret checks remain as assigned in D. C1 resolves transport, not all these cells. These N4/N1 identifiers are distinct from the review's N4 and end-10 N1. |
| G01–G18 slice-2 cells | N9 principally G01/G04/G08/G10/G14/G16 positives; N4 human-gap variants of G04/G06/G10/G12/G14; R1 only the G18 version/shape diagnostic-accounting subcase, not all precedence or G18 cells. All other D contrasts remain: refs, auth, Q refs/cap, basis, native assessments, minimum/veto, settlement, adapters, retry, F1, valid-only salvage. No item above excuses G02/G03/G05/G07/G09/G11/G13/G15/G17. |
| Four §8 2b gate cells | iv-r T8 D1 and D2 second cutover; iv-f T9/T24 D1 and D2 third exit. N9 and assembled producer prerequisite; N4 if their histories use human clearance. Replace placeholder/self.fail stages with real qualified showing and in-run U, actual integration/run/fence effects. Distinct-stakeholder route unnecessary. Slice 3 still rebinds all eleven consumers. |
| A07 distinct-stakeholder subcell | §7 scoping decision: assign/build S42-ADOPTION under A or recorded transfer under B; N4 and repaired `/4` non-authorship required. Waiting is not waiver. |
| Combined 2b acceptance | F3 closed and Core rerun; protocol G2 YAML/consolidation rechecked; all assigned cells and assembled checks per D §9/R §5.1. S-42 adoption/A07 must qualify under §7 A, or the stakeholder must record B's changed slice closure and later G2 obligation. Mere disclosure cannot close the accepted row. No G3/G4 or F1 lift inferred. |

**Order.** (1) Obtain §7's coordinator/stakeholder scope disposition before claiming combined closure;
independent work can proceed meanwhile. Record the detailing owner's N9/N4/R1 readings and cross-family
check this draft; disposition F3 with its custodian in parallel, without editing evidence here. Rebind the accepted 2b contract, including
any still-proposed portions of D; the prior build reviews do not accept all detailing. (2) Qualify bounded
conformance repairs at source/Admission, preserve old systems and update derived-version/showing bindings as
needed. (3) Build both Q/U producer routes together under the accepted schema-2 `/4` source contract and perform
ordinary signed R43/positive cells. (4) Complete four gate cells and G14/A12 on the final assembly, then required
fitness/protocol/full affected checks; hand individual receipts to slice 3. (5) Close adoption/A07 under A
or apply only B's explicitly recorded reduced slice closure, keeping its transferred G2 obligations open.
Carry all broader L10 limits. R1 gates only its diagnostic subcase, not unrelated R43-7/G18 tests.

## 9. Remaining carry and acceptance boundary

The pending list was read beyond its first section. Current dispositions and residuals:

- C1/Q37: SD-285/286/287 and composed build `14e4514e` have the recorded cross-family PASS; end 10 is
  `0e98e8af` + model `a07ffe78` + B1 test repair `8f87c3b3`, with bounded recheck PASS. They no longer wait
  for those builds. Both ACCEPT stops still exist at `engine.py:1302–1308`. No producer qualification inferred.
- C1's source rows retain digest/state without inline artifact text; inspection's byte-bound clean-scan rule,
  withheld/unsafe result and incident routing remain. Q37 `/4` requires real non-authorship; an attestation does
  not override recorded authorship. `/1`–`/3` legacy reach stays a stated L10 limitation, not silently repaired.
- End-10 F1 is disposed at the base-sensitive Admission owner: post-end-base envelope refusal is correct;
  issue-base adverse-verdict salvage works (task result rejected). All-adapter preservation of the applicable
  issue base is still unqualified. N1's real `/3` -> `/4` adoption trajectory is still unqualified; the forced owner control is not
  migration evidence. Integration-design revision 21 also records the unforced retained-part re-partition and
  partitioned `CONTRACT` limits; none is a new semantic decision.
- L10 still owes SD-283's uncovered PG12-Q R8 shadow-boundary limitation, Q37's frozen-system disclosure and
  genesis N2's entropy-dependent false-refusal limit (not a pinned constant threshold). C1/Q37 review limits
  also retain signed `/4` PLAN_ACCEPTANCE and offer-collection pipelines unbuilt, withholding without a scan
  result, no-hit not clearance, and A12's ASCII-only count. None is closed by this draft.
- The two earlier protocol G2-YAML errors have a recorded repair on round 227. The required consolidation
  suite was rerun here; its receipt belongs in the delivery report. It is not a whole-protocol-suite claim.
  The initial draft found and corrected pre-existing YAML quoting defects in the integration design's
  `status` and `decision` scalars; the repair preserves that representation fix.
- No consumer hand-back is automatic: D §8's eleven cells plus four separately counted 7a/L9d subcells,
  PG12-Q/Q07–Q09/Q16/Q13/D31 applicability and Phase-F/group-3 positive Admission accounting retain their
  respective owners. Symbolic cases or another gate's admission cannot close these receipts.

The A07 scope question in §7 needs explicit coordinator/stakeholder disposition; it is not a request to
re-accept the settled designation grammar in SD-280–287. N9/N4/R1 conformance readings stay with their owners.
If broader N9 witnesses, N4 ineffectiveness-only, R1 suppressed diagnostics, or a weakened containment boundary are desired,
the delivery report supplies self-contained alternatives for the relevant owner/stakeholder. Technical Review
cannot accept those semantic departures or any product scope beyond the requested deliverables.

## 10. History, inspectability and evidence envelope

The initial draft activated Project Engineering Memory (PEM) through GL's P1 binding. The repair reuses
that unchanged base/scope and HAS below as prior draft evidence, not a fresh schema-validation run.
Project policy designates `main`; local
`origin/main` resolves to `af02a1ac6236e51e99fec3b981f88c0fa3317699`, independently corroborated by SD-144's
accept-and-publish record. Accepted PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` was extracted read-only
and schema-validated: five families, zero notices. Every family's canonical metadata was searched. Coverage
is UNINITIALIZED for SSDS; no absent entry proves absence of relevant history. The candidate's inherited
`1561797125622f355f84eb27319f87e8fa4227d9` is not a validated overlay over that publication and was not composed.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-evidence lesson; real-owner obligations independently come from C, D and R.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol-profile replacement; frozen ruleset requirements are independently SD-owned.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No router or generated-package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback or recovery publication.
```

The bounded history fallback is the named review origins, decisions, code and end-10 receipts, not a complete
repository archaeology. The Codex memory registry oriented intake only; current identities were rebound locally.
No PEM update, recurrence claim or promotion is made.

Material record for this draft: exact owner readings, code-path observations, alternatives and proposed
selection, pending cell dependencies, immutable input bindings and actual check results. Reader questions are
what blocks a cell, who can decide, what must be tested, and what remains unqualified. **Within this deliverable:**
this document and agent report only. **Within a later authorized build:** existing source/brief/inspector and
retained refusal surfaces required by M/C/D, with the proposed tests above. **Beyond this deliverable:** runtime
implementation/qualification, new product views, evidence migration, live ledgers or scientific acceptance.
No retention/projection behavior is changed here, and no new product inspectability surface is accepted.

Required answers: (1) material repair findings are both F3 offenders and manifest/path custody, A07's
accepted slice-2 obligation without an assigned lifecycle build, N4's refusal/no-effect distinction, N9 discovery
breadth and REVIEW_REVISION, and task A's bookkeeping limits. R1 remains scoped to diagnostic accounting.
No scientific finding or delegated result.
(2) This prepares engineering decision evidence and reviews recorded engineering results, with local static/
unit checks; no scientific realized result or scientific human-gate evidence. Null envelope: named source,
records and checks examined; no new gate/ledger histories, all-adapter investigation, model campaign, full
SSDS/Core/protocol/package acceptance, install, real adoption, scaling or scientific adequacy examined.
Materiality is whether the omission could grant unsupported relief, hide a failed check, alter history or
falsely close a qualification.
(3) Two documentary candidate pairs are known in this lineage: initial `b70dfbab` and this one repair
after the Claude check. The initial run also disclosed a post-parse quoting correction; transient earlier
edit count is not independently reconstructed. Selection criterion: resolve the named blockers/notes while
preserving accepted semantics. Conceptual alternatives are not executed implementations. No runtime variant,
mutant, model/parameter search or held-out data in this repair. Prior builders' and reviewers' variant histories
stay with their records; no whole-campaign count or independence claim. Exact checks, repair commit, input
hashes and bundle are in `scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-PRECONDITIONS-REPAIR.md` in the source repository.
