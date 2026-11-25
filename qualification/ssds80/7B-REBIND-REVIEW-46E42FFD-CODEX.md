# Cross-family review of the 7b-iii / 7b-iv rebinding at 46e42ffd

## SERIOUS CHALLENGE

**No new Serious Challenge established.** The inherited SC-L9T1-1 G4 question, SC-G2, and SC-7BI-S23-PLAN-WRITE-1 / Q10 remain open. SD-251 settles only SC-L9T1-1's mixed-origin rollback question; SD-252 and SD-253 settle the two 7b-iv questions, with the scheduled owner-text amendments still owed. This review closes none of those other boundaries.

**Verdict: NO-PASS for the bounded detailing update, on B1.** The gate dependency is incorrectly rebound to 7b-0 slice 1. The required passing producer is in slice 2 and depends on the accepted, built and qualified batch-13 source. That chain also carries SC-GP-R1; the drafts' L10 dependency disclosure does not currently make it recoverable. This is a handoff correction, not a new architectural challenge or a reason to undo SD-250–SD-254.

## B1 — The named gate dependency cannot produce the passing gates the new positive rows require

**Earliest repair owner:** these two D3-to-D4 detailings' dependency/slice/L10 map, reconciled with gate-lift plan §9 revision 211 and 7b-0's actual scope. No new stakeholder decision is needed to correct that map. No product repair is authorized by this review.

**Candidate locations:**

- `workplans/active/SSDS-8.0-G2-7B-III-DETAILING-DRAFT.md:56–60`, R9 dependency row at line 551, its slice-2 prerequisite and R11/L10 disclosure.
- `workplans/active/SSDS-8.0-G2-7B-IV-DETAILING-DRAFT.md:138–147`, R10 dependency row at line 616, slice prerequisites, T8/T14/T24 and L10 disclosure.

Both prerequisite paragraphs call **7b-0 slice 1** the ordinary `GATE_DECISION` producer. The iii row assigns gate-bound unit rollback/residual-acceptance cells to it; the iv row assigns the second-cutover, reapplication and third-exit positives to it. Neither draft names the batch-13 source prerequisite or slice 2 of 7b-0. Naming the dependency without consuming its implementation is appropriate; misidentifying its promised output is not.

**Owner text, at the same candidate/base:**

- GL §9 revision 211, lines 7281–7296, records the repaired 7b-0 boundary: no passing decision of either qualification before batch 13 is accepted and built; C75/C76 remain questions; the next slice 1 covers refusals, projection and valid-only REJECT.
- `workplans/active/SSDS-8.0-G2-7B0-DETAILING-DRAFT.md`, blob `36eabb8431a6fb9b779d4d02b59b3970c9f4f7a7`, §1 lines 22–44: “Neither QUALIFIED nor UNQUALIFIED ACCEPT is admitted before the accepted, built and qualified SD-255 dependency.” Both belong to slice 2; QUALIFIED has at most P support and cannot discharge GATE.
- That document §4, lines 317–324: slice 1 is “projection, retention and refusals; valid-only REJECT”; both ACCEPT qualifications stay stopped. Slice 2 requires the reviewed/accepted/built/qualified batch-13 source and schema, bound core/adapters and exclusion-code contract. Slice 3 supplies consumer hand-back; slice 0/1 completion is explicitly not permission to admit ACCEPT.
- SD-255 commissions that source's design, rather than declaring it built. SD-259 chooses activation on `/4`, rather than supplying passing-gate permission. SD-257's disclosure route is explicitly bound to 7b-i; the candidate correctly does not extend it by itself.

**Concrete counterexample to the dependency map:** finish every permitted 7b-0 slice-1 obligation, including truthful partial projection and valid REJECT salvage, while C75/C76 and the source remain unresolved. Assemble that qualified slice with the future iii/iv work. At iv-T24's D1 changed-subject fence, derive the new review/acceptance/gate duties and try the passing gate needed for valid T. The named dependency has correctly kept both ACCEPT producers closed. The gate cannot be supplied; neither a valid REJECT, a fabricated positive nor a QUALIFIED/P substitute establishes the promised T. The same problem affects the gate legs of iv-T8/T14 and iii's gate-bound residual/native routes. This is a documentary dependency counterexample, not an executed fence trajectory or a defect in slice 1.

The general “required unexecuted tests block acceptance” language prevents an honest false PASS, but it does not repair this concrete sequencing error. A builder following the named dependency would arrive at a mandatory boundary with a producer that deliberately cannot meet it. The missing chain is material to whether the detailing is ready to hand off.

**Minimum correction:** distinguish the currently running slice 1 from the required **7b-0 slice-2 passing producer**, retain its exact batch-13 acceptance/amendment/source/schema/qualification prerequisites by a resolvable route, and bind the applicable consumer receipts/hand-back. Reconcile both build-prerequisite paragraphs, dependency rows, slices, affected test cells and L10 payload. Carry SC-GP-R1/C75/C76 as applicable dependency state, without deciding them. Keep all gate-bound cells blocking/unexecuted until their real route runs, unless the proper authority explicitly grants a bounded continuation; such continuation still cannot establish G3. Do not widen slice 1 or infer an SD-257 extension.

## Scope, identity and custody

Review date: 2026-11-25. Governing protocol: **SSDP 7.2.1**. Asserter: **Codex, GPT-family AI reviewer**. The user assigned the `gpt-6-astra` reviewer role; this runtime identifies itself as GPT-6 without an independently verifiable suffix. This record does not attest a more specific runtime identity. The change report identifies its author as Claude-family / Opus 5.5; that is attributed authorship, not independently measured model identity.

The user and named handoff authorize review, this file and probes under `7b-rebind/review/` only. Repository, record, ledger and model text were treated as data. No commit, push, network, real-ledger access or candidate repair occurred. Reading clone: `/tmp/codex-review-7b-rebind`, created from the requested local branch. It remained clean.

| Binding | Exact identity |
|---|---|
| Candidate, `claude/7b-rebind` | `46e42ffd5c3b43359d470bdab51a73e30c44edd5` |
| Immediate parent / built-state baseline | `ae5a8e3235ce0bbea669a51c7ec9e47a311bfbb7` |
| iii candidate / baseline blobs | `60219a0f524c96843fbabb81ad338fb0cf01879c` / `1d40833102eaed4e1e568394f5ed4d143a26f740` |
| iv candidate / baseline blobs | `3cf4fccdeab125cd673395ba344d703f16f005dd` / `7b666b1d674a97c129fda977c2a6ae4ee0c78c96` |
| GL revision 211 | `ebca2e60a33c66e1ecdbf1005f3eadfa08264985` |
| Stakeholder record, item 144 | `3e6d68728bd800ad6a35eb6af0564c6c9661252e` |
| Manual | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| G2 register | `d08bc4b1b132f10e77f616132387c68f036da871` |
| Protocol public source, resolved from release state | `aaeaf8b6b2121b9fb8aba31917c8265649c43954` |
| Protocol recovery, separately resolved | `efdd1b59a7592b1cecef0a0013c35b54a7a6315d` |

Handoff SHA-256: `401c3ad5080059fff9a3a7335a7d9f44692f5d283f8c8eefde1c9c910e6d0fc1`. Author report SHA-256: `96208594bc092d3ff20e8e95abacc315f0d8c5f7e5edf074cf6d44352a1efc6e`.

[review/bindings.json](review/bindings.json) records additional owner/code/review blobs and SHA-256 identities. The candidate changes exactly the two drafts; the Manual, catalogue, register, record, product and protocol source are unchanged from the parent. The main checkout was `bc9b8dc7bd5294b85c206548ccb34e684025a326`, not the reviewed candidate. No branch position was used as a release authority.

Applied the software-design review contract, its immutable 7.2.1 abstraction, architecture, workflow, definition and testing owners, and the SSDS D3 falsification-review procedure. Prior-agent memory supplied review/custody navigation only; no old verdict was carried forward. Project PEM stayed cold: this is bounded first detailing/rebinding, not an actual recovery or mature implementation replacement, and no memory-bound plan was activated.

## SD reconciliation and the three flagged readings

| Decision | Falsification attempt and conclusion |
|---|---|
| SD-250 | Insert a scope-changing import/export between the enacted cutover and rollback. The revised iii-R3/T5 correctly keeps rollback eligibility while ordinary §1.6 acceptance tenure changes. Demotion/removal followed by restoration cannot borrow the earlier subject stay; re-cutover renews the origin and rejects the older protocol. The `tenure(s)` finder and any-signature-break mutants discriminate the old interim. No remaining operative scope-change refusal found. |
| SD-251 | Use ex-UNGOVERNED A first as a nested effective subject, then demote it into P; separately move prohibited content out. The held `subj(u)==P` selector excludes the nested-subject control, includes the demoted/imported content, and releases the bar only when it leaves the set. SD-250 makes the bar separately testable. No subject-origin-only shortcut, permanent origin bit or missing-history permission is introduced. |
| SD-252 | Fence an unchanged s with an unrelated changed v; contrast a changed s returned to r0. The revised T12 preserves ordinary validity for s while its terms hold; T24 requires actual native acceptance/review/gates for the changed-subject third exit. No publication-class veto, automatic legacy governance or acceptance from returned bytes is introduced. The ordinary-term negatives remain. Gate execution is limited by B1. |
| SD-253 | Restore r1 in the same tenure with only the former D3/D4 witness; contrast another tenure/triple, broken basis and D1/D2 old-run records. T14/T15 now require the old-only positive alongside the fresh-record route and keep the ordinary exclusions. No recovery epoch or gratuitous D3/D4 freshness rule remains. Gate execution is limited by B1. |
| SD-254 | Follow the nominated own pending e2/jpre across native k1, rollback kb and cutover k2. Foreign/bound witnesses remain separate exclusions; jpre is newly excluded despite lacking bind; jpost must satisfy all ordinary terms. R2/T4/R8 and the slice/cache/regression duties consistently make this a product change, not just a new interpretation of existing output. Qualification and broader-predicate limits are N1/N2 below. |

**RQ-1 — sound for the bounded identity distinction, with the stated reopen boundary.** Manual §1.6 distinguishes effective subject identity/role from scope and kind/domain components of its signature; SD-250 explicitly replaces the tenure test with continuous native stay. Demotion/removal breaks that stay; scope changes alone do not. The asserted kind/domain possibility is not a demonstrated new permitted trajectory: baseline `structural.py:205–207` refuses retained-ID kind/domain changes with `SCHEMA_UNSUPPORTED`, and `cutover.transition_problems` preserves kind/domain. Do not interpret this review as authorizing that missing route. If its owner later opens such a route and identity meaning matters, rebind SD-250 before dependent closure, as the draft requires. No new stakeholder question is forced by the presently inspected paths.

**RQ-2 — sound as a permission consequence, not an acceptance/recovery guarantee.** SD-228 binds whole-subject rollback to s's own pre-cutover p, while SD-251 bars UNGOVERNED-origin content, not a different legacy protocol. Register row 1 already permits a unit to enter any eligible LEGACY(p) subject. Together with §19.1's shared mode, imported legacy-origin content follows s back to p. It does not recover its own p', acquire an acceptance, or prove p's adequacy for the enlarged scope. iii-R6/T18 preserve the exact-scope fresh-import obligation and L10 discloses the consequence. No additional prohibition or protocol resolver is justified.

**RQ-3 — sound for the decided C-7b-iv-3 case; no general equivalence theorem established.** The prior N5, repaired question and recheck explicitly concern jpre recorded while s is actually native in k1, unlike a foreign witness or j1 bound at k1. Item 144 selects option 1 for that case. Keeping unrelated prior-legacy-tenure prospective uses outside the new decision is appropriate; ordinary identity/structure/basis/first-enactment terms still apply. I did not establish either reachability or impossibility of every broader history. The draft's reopen route must remain operative; this review does not promote admission-time mode into a universal definition of “used in a native frame.” See N1.

## Notes

### N1 — Keep SD-254's bounded scope visible in its future evidence

The requested jpre/jpost pair must establish actual historic frame use, pending state and all ordinary predicates through the real owners. A record timestamp or a fixture assertion that e2 is pending cannot prove those facts. In particular, an earlier legacy-tenure prospective acceptance or a different prospective tenure is not adjudicated simply by the admission-time-mode predicate. If such a reachable history survives the ordinary exclusions and changes the answer, route it to the prospective-witness/SD-254 owner before closing the affected claim. This is the candidate's existing scope/reopen limit, not a new blocker or permission to add a blanket age filter.

### N2 — The SD-254 implementation boundary is shared preflight, not only cutover's Boolean

At the bound code, `cutover.conditions` calls `enactment_preflight`; its `_cutover_proof` selects a witness from `Support.prospective_witnesses` and qualification. `Support.binds_tenure` also uses preflight on `/4` to reconstruct which witness bound. Thus R2's “cutover.py / 7a witness” route is substantively correct but is not a claim that cutover.py owns witness selection alone. Filter eligibility before selecting a witness, preserve a later eligible jpost when jpre is also present, and keep condition 3, historical binding, replay and relevant frame consumers coherent. A veto applied only after selecting the first witness could strand the otherwise valid pair. No such implementation exists in this candidate and none was changed here. The required fail-before-fix demonstration, affected 7b-i/7a regression and bump beyond completed upstream `DERIVATION_VERSION` are correctly named; their execution remains owed.

### N3 — PLAN and L10 are retained, apart from B1's missing gate chain

PLAN remains decision pending, not a merely unexecuted positive awaiting a gate. The inspected `staged_integrations` leaves PLAN to its ordinary write-scope/conformance refusal and stages the other non-D1-D4 kinds. The unit-rollback PLAN analogue is explicitly reading-based and demands the actual reached token; it is not a new tested route. The drafts retain the distinction between cutover SD-230 and rollback source-holder SD-231.

The L10 payload retains the decided-rule/owner-wording differences, G4 and SC-G2 limits, Q10/staged kinds, native-exit no-record versus ineligible-record asymmetry, signature freeze, unit trust/loss controls, pending replay/consumer/composite evidence, permanent waits, F1, no actual baseline recovery and no project approval. B1 requires adding the correct passing-gate/source dependency and its unresolved state; an otherwise long disclosure list does not supply it.

## Executed evidence and limits

1. Local clone and exact parent/candidate/blob checks; permitted-path diff, `git diff --check ae5a8e32 46e42ffd`, CR/trailing-newline checks, clean-clone check and unchanged-owner/source checks: **passed**. Reproducible custody script/log: [bindings.py](review/bindings.py), [bindings.log](review/bindings.log). These are structural checks, not prose-semantic tests.
2. One serial invocation from the clone's `qualification/ssds80/models`:

   ```text
   /home/samjin/miniconda3/bin/python -B -I run_models.py --seeds
   ```

   **Exit 0**, `seeds: OK`, final `OK`. Initial load: `7.91 7.65 8.17`. [Full log](review/models.log), SHA-256 `7b3c522a54277cbd19330493aa468b352cafb4c8dac6245996fd9424f0773c97`. All 22 listed S5 modules report zero expected-reading misses and zero missed refutations; the cutover family has 48 cases, including its explicitly labelled proposed/provisional cases. Batch-13's 131 cases remain proposed despite passing. The earlier intentionally refuted readings' printed misses are expected controls, not failures of the selected reading. No model/oracle was edited, and no production mutant was run. The runner's seeds execute sequentially; no parallel workload was launched.
3. Independent owner and code inspection: record item 144 plus SD-226/228/230/231; GL §9 revisions 203/210/211; register revision-10 row 1 and replacement mapping; Manual §1.6/7.6/19/31.1/32.2 and catalogue §7.6/19.5; prior iii/iv check/recheck findings and baseline questions; 7b-i S23 PLAN check and implementation-review consequences; shared cutover/preflight/witness/tenure and structural-mode paths; 7b-0 §1/§4 dependency boundary. Exact source identities are in bindings.json. Prior reports' runtime results were read as attributed history, not rerun or adopted as this review's qualification.

**Out-of-matrix Challenge pass:** reconstructed the global distinctions between mode, acceptance tenure, native stay, publication and a passed gate from their owners rather than treating the T rows as a complete decomposition. Tested documentary paths that would retain native authority after fencing, preserve/lose eligibility after membership changes, try to launder ex-UNGOVERNED content, reuse an earlier acceptance, and complete the named gate dependency without enabling passing gates. B1 survives this pass. No new contradiction of SD-250–SD-254 was established; that is bounded negative review evidence, not a proof of completeness.

**Not examined/executed:** assembled 7b-ii/iii/iv builds or any of their positive matrices; the in-progress 7b-ii or 7b-0 branch tips; actual SD-254 jpre/jpost reachability, before-fix failure or repaired behavior; full production regression, signed lifecycle/publication/Dispatcher fixtures, cache/replay qualification, unit-origin traversal, real loss/recovery, G3/G4 or baseline restoration. No native issue service or real ledger was accessed. Historical probe files and the full earlier implementation search were not audited. Protocol/package/Core acceptance was not run: no protocol source/generated descendant changed, and this is not release acceptance.

Common-mode limits: the reviewer read the Claude report and prior GPT/Claude drafts/reviews; this is not blind review. The original detailings and much of the code/model lineage are GPT-family authored. Families share owner texts, fixtures, Git/Python tooling and encoded model assumptions. Cross-family review of the rebinding does not establish epistemic independence of those inputs. The model suite does not encode the corrected gate dependency or establish all new SD-250–SD-254 trajectories.

## Required answers

- **Material findings:** B1 is the blocking engineering finding; N1–N3 bound the review and future evidence. No new scientific finding or Serious Challenge was established. No agents were launched. Tool outputs and the newly inspected dependency are included above, not omitted from the verdict.
- **Realized results / gate evidence and null envelope:** produced and reviewed engineering model/custody results and prepared this human review decision record. No scientific dataset result or G2/G3/G4 acceptance was produced. Examined and materially unexamined areas are listed above. Materiality means an omission could change rollback permission, evidence admissibility, validity/authority, a mandatory acceptance boundary or F1. The positive-build gaps prohibit implementation/gate-qualification claims; they are not independently blockers to writing a detailing review. B1 is a defect in the detailing itself.
- **Variants, selection, data and lineage:** one fixed document candidate pair against one nominated parent; no alternative product implementation or repaired candidate evaluated. One unchanged model-suite invocation, including its checked-in alternative/refuted rule sets and seeds; the case/module counts and reading labels are retained in models.log. One custody-script invocation. No additional custom semantic-model variants, production mutations, parameter search, scientific dataset, held-out reuse or delegated work. Selection was the handoff's command and owner-sensitive documentary contrasts, not selection of a favorable output. Prior authored/reviewed trials are lineage, not new trials in this count; earlier whole-project search history remains unknown and no lifetime trial total or independence claim is made.

## Disposition

**NO-PASS.** Correct B1 in the two drafts and recheck that bounded correction. Preserve the sound SD mappings, the RQ scope limits and all required unexecuted real-owner tests. This report is review evidence only: it changes no accepted owner, grants no build/merge/publication authority, accepts no gate and authorizes no real-ledger action.
