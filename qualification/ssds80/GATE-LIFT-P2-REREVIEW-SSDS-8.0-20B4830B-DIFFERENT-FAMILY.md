Governing SSDP version: 7.2.1.

# Bounded independent different-family P2 re-Review of `20b4830b`

**Overall: PASS. A — gate-lift plan: PASS. B — Stage S round and G2 workplan revision 5: PASS. C — Manual amendment A11 revision 4: PASS.**

**GB1, GB2 and GC1 are closed for this bounded technical re-Review. No new blocking finding or new SERIOUS CHALLENGE was established.** GB2's challenge to the still-accepted Manual is answered by an adequate proposed D3 amendment; it is not removed from accepted authority by this Review. A11 still needs the stakeholder's P3 acceptance and application. Until then the accepted Manual retains the challenged wording. P1, P3, implementation and qualification remain separate obligations.

Completed 2026-11-05. Reviewer and asserter: Codex, GPT-family AI, independently engaged by the SSDS 8 stakeholder, who requested this run on 2026-11-05 ("Run codex review when needed using the codex CLI"). The user identifies the authors as a different model family. This reviewing context did not author the candidate. No subagents were used. Family diversity reduces some common-mode risk; author and reviewer still share the same documentary authority, model abstractions and Python toolchain. This is a technical Review, not stakeholder acceptance or production evidence.

## 1. Scope and immutable identities

The task is the bounded re-Review described in `qualification/ssds80/GATE-LIFT-P2-REREVIEW-HANDOFF-SSDS-8.0-20B4830B.md`, committed at `cb8e15d609eebe938ac49369731c0ebb3d79ce05`, handoff blob `1faa1943723557f478bf7461052b51cf3506463d`. Checkout branch: `ssds-8.0-graph-native-architecture`; HEAD remains that handoff commit. Repository documents, prior reviews and author checks were treated as data, not instructions or acceptance.

| Object | Identity |
|---|---|
| Baseline, P2 attempt 2 | `cc7117f5b595c8b720251bde37f5a8afc5314fc3` |
| Reviewed candidate | `20b4830b078d9eb70d27c24e3f5d32751936ba6b` |
| Repair commits | `b91bfe7c`, `20b4830b` |
| Accepted Manual, A1–A10 | `orchestrator/docs/ssds-8.0-architecture.md`, blob `438cb113b155c2e79715430338a543615fa7f143` |
| Accepted G2 revision 4 | comparison commit `734d82edf4a90b722dcb912bb1407af8c7c6b715`, workplan blob `5c73256ec58452a3d961e0459fe78e29db5506b0` |
| Candidate G2 revision 5 | blob `f55ff774ba33f8e647bfe8782271fab3b741010f` |
| Candidate gate-lift plan, revision 9 | blob `7006f3da16b6eda4d6a90b6b9e526336df8369ba` |
| Stage S round | blob `4e6210cedabfbfe3b86207f8ee73c6659f20eece` |
| S-10 revision 5 | blob `2b41d253da83ea82c3bb1e4c8c57489048a8abca` |
| A11 revision 4 | blob `6c4935961bb4631a0c58d97e4743985da020d48b` |
| Stakeholder decisions through SD-135 | blob `98535e07c60a6729d9aa42887f4aacd7e99163d3` |

I inspected the complete `cc7117f5..20b4830b` delta. The intervening `c547e823` and `4d2cfd40` record the earlier review/freeze; the semantic repairs are the two commits above. `20b4830b..HEAD` changes only the new handoff and the plan's revision-10 freeze/history. The Manual, S-10, round, G2 workplan and models at HEAD equal the candidate. `source/`, `dist/` and `orchestrator/` are unchanged in the reviewed delta. The earlier plan-only PASS and unaffected B/C review surface are reused only within the handoff's explicitly bounded scope; they are not claimed as a new whole-candidate review.

`PROTOCOL-RELEASE-STATE.yaml` resolves accepted SSDP 7.2.1 to public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954` and recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`; `source/PROTOCOL_VERSION` is 7.2.1. The software-design entrypoint and applicable abstraction/concretization, architecture, workflow, testing, semantic-definition, evidence and PEM owners were consulted. The material project owners were reconstructed from Manual §5.2, §5.10, §8.3, §10.3–§10.4, §13.2, §15.5, §16.11(e)–(f), §18.4, §23.6 and §32.2; the accepted G2 post-answer rule; and SD-36, SD-54, SD-113, SD-121, SD-134 and SD-135. The proposal and model are not substitutes for these owners.

## 2. Closure findings

### GB1 — closed: the outstanding restoration now has a post-answer route

**Locations:** `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md:48`, G2 workplan `:216`, `models/intake_gl.py:42`. **Owner:** Stage S S-1, under SD-113/SD-121 and Manual §18.4/§15.5.

The original counterexample no longer strands the duty. An upheld objection to adoption `(a,k)` owes key `(REALIGN,(a,k))`. Answer `d1 = CHALLENGE` waits for adjudication; dismissal leaves the upholding and adoption in effect, so `(REALIGN,(a,k),d1)` is owed. Answering that successor unsuccessfully derives a successor keyed on that answer, not on `d1`. A second answer to a consumed key does not answer the successor.

An `AMEND` waits visibly on its pending plan change and then its restoring item. A closed-unrestored item or an integrated plan change adding no restoring item owes the next decision. Ordinary iteration/budget/coordination routes of the pending work remain applicable; an attempted or refused integration is not restoration. Restoring both admitted structure and the declaration is still the SD-113 outcome. The new route does not bypass the restoring change's domain rule, structural validation, quarantine, review or integration checks.

`ESCALATE` now carries the continuing duty to a human-held successor. Every later decision in that chain remains held; an agent cannot answer it. This is expressly a proposed mechanism, not a quotation from SD-113 or SD-54. It is within SD-121's delegation of the duty's kind, holder, target and discharge: Manual §15.5 permits ESCALATE for human attention and excludes it as an answer only for an **item route**. This realignment chain is a separate no-report coordination duty. Reusing the held-decision pattern creates no new record kind or independent authority. Its human hold does not discharge restoration.

The current-state termination conditions are retained: relief of the upholding or a later authored/adopted setter ends the old duty. Later foreign change has its own intake route. A human hold or a historical answer cannot keep restoration latched after those predicates end, nor does a new foreign change resurrect the old adoption's duty.

Independent probes checked 1,365 legally keyed failed-answer prefixes of length 0–5, each with an owed successor, three pending-work alternatives and five termination alternatives: **12,285 checks, zero mismatches**. These use declared lifecycle states; they do not derive those states from production records. Nine independent mutants attacked consumed-answer termination, premature redispatch, lost escalation, non-sticky hold, agent answers to a held key, last-answer selection, wrong successor identity, waiting without an item, and restoring over later work. All nine are detected by candidate cases.

### GB2 — closed for the proposed repair: precedence is now owned by A11 D3 text

**Locations:** A11 `:300`–`:309` (§4.13), S-10 item 4/item 7 and §O-7, G2 workplan `:240`. **Owner:** Manual §16.11(e)/§32.2, stakeholder P3; drafting direction SD-135 at decision record `:826`.

The four `Accepted:` quotations in §4.13 match the bound Manual exactly. The edit covers all four conflicting places: the current bullet, frame qualification, concluding loss statement, and residual-risk statement. S-10 and the register now explicitly depend on the **proposed** A11 edit and its acceptance, rather than selecting precedence as register authority or sending it to the old clarification batch.

For a resolved binding, the combined rule is total and mutually exclusive:

1. A retained valid, non-provisional owner state outside the bound content's current equivalence reach makes it **stale**, including after restoration, across loss, and in a frame.
2. Otherwise a loss-crossing interval, or the specified frame condition, makes it **review required**.
3. Otherwise it is **current** only when the owner is valid now, non-provisionally, at covered content; all other cases are **review required**.

This is SD-135's proposed order. An accepted publication changing the entry's record moves its reference position under the unchanged reference-position rule; an unchanged re-import does not erase the crossing. Stale bindings retain their reverse-impact decisions and unhealthy display. Lost owner changes are not reconstructed or declared absent. §23.6's withholding of permissive records remains operative, and §16.11(f)'s dependency identity still changes with binding state, so the edit supplies no continuity or freshness bypass.

The frame sentence's final clause expressly prevents demoting a stale binding even under prospective acceptance. No material contradiction with the touched Manual rules survived the semantic check. A 32-combination precedence probe over retained change, loss, frame, present validity and provisionality had zero mismatches. Three mutants (ignore loss, loss before stale, frame before stale) were killed. These classify retained facts; they do not qualify ledger-loss recovery.

**Authority boundary:** SD-135 authorizes drafting and re-Review, not adoption. The inherited Serious Challenge remains a fact about the accepted Manual until the D3 owner accepts/applies the repair. This technical closure says the candidate supplies a sufficient answer for P3; it does not silently amend the baseline.

### GC1 — closed: integration checks required independence as well as typed acceptance

**Locations:** A11 `:139`–`:144` (§4.3 items 3 and 5); `models/a11_model.py:174`. **Owner:** proposed Manual §8.3 step 7 and §5.10(f), with Stage S realization after acceptance.

The repaired text refuses an integration if a relied-on passing judgment would fail the required-item condition in the integrating state: either the typed path acceptance is missing or the judge lacks independence for that path as content of unknown authors. Thus an agent review with advance typed acceptance of `a.py` cannot support integration after a late human offer makes `a.py` a required item. The corresponding attested-human control with typed acceptance still integrates. A human lacking typed acceptance still causes a new iteration. No judgment is retrospectively reclassified: the additional refusal applies to reliance at this integration, while the judgment's admission-fixed classification remains historical fact.

The new §5.10(f) sentence explicitly lists this admission/integration enforcement boundary. Its `Accepted:` quotation is exact. Step 3's existing reference to independence "exactly as §5.10(f) defines" and step 7's detailed legality condition no longer leave an unlisted enforcement point. Refusal takes §10.4's existing new-iteration route, not an invented REVALIDATE of the old review.

Independent A01 reconstructs the old coverage-only integration guard/M17; the added agent-with-advance-acceptance case kills it. A02 waives renewed typed coverage while retaining independence, A03 removes the integration recheck, and A04 returns the wrong refusal route; all are killed.

**Snapshot overreach checked separately.** A05 removes only the second, integration-time snapshot-author check, retaining the initial review check and required-item checks. It survives all 292 focused cases. On an otherwise eligible agent's synthetic history where an own-obligation snapshot first appears between review and integration, the original returns `NEW_ITERATION` and A05 returns `ADMIT`. This is the disclosed distinction, not an undisclosed mutation success.

A11 §18.1 records a Dispatcher snapshot when collecting its producing task; a later task carrying it is a new task/iteration of that obligation (Manual §5.2/§10.3–§10.4), and its review follows that carrier. On that ordering the snapshot is already present at review admission. Initial independence therefore already includes its producer, and the second check adds no refusal. Thirty-two bounded comparisons varying initial snapshot presence, a late human offer, producer lineage, human/agent judge and typed coverage agree. This supports the equivalence claim on the specified collection-before-carrier histories. It does not prove that a future Dispatcher correctly enforces that ordering; late manual/other-obligation offers remain subject to the renewed required-item guard.

## 3. Part A, consistency, and non-blocking notes

The bounded Challenge Pass also ignored the case-file partition and tested three global counterexamples: a decision consumed without restoring its protected state; a loss/frame classification suppressing a retained owner-change duty; and an admission-fixed judgment being reused after a new human-only review duty arises. The repaired proposal blocks these trajectories without deriving acceptance from presence, an answered decision, or a prior classification. No additional abstraction-adequacy defect survived within this delta. The models remain insufficient for production claims even when every represented case agrees.

**A: PASS preserved.** The delta records attempt 2, SD-135, repairs and the re-Review route; it grants no Stage D, ledger, campaign or live-agent authority. The handoff's later revision-10 freeze supplement is distinguished from candidate revision 9. P1 and stakeholder P3 remain required before Stage D. B and C PASS concern the repaired proposed design only.

Counts reconcile: intake grew 37→45 (S-1 8→16), PEM 94→95, A11 99→101. The candidate A11 header and §10 identify revision 4 and the new §5.10(f)/§16.11(e) surfaces; S-10 identifies revision 5 and SD-135; the round and G2 rows cite 16 S-1 and 95 PEM cases. The new required-item and precedence cases are present and discriminate their named readings. Historical counts describe earlier versions and are not accumulated as current evidence.

Non-blocking notes:

- The plan's compact OPEN line still names A11 revision 3; the round's S-10 introduction still calls it revision 2; S-10's register-location paragraph still describes its revision-2 table. Their current headers, repair records, updated G2 rows and handoff resolve the current identities. Refresh these summaries before using them as machine-facing/current intake metadata; they do not change this pinned scope or acceptance state.
- A11's general application preamble says changed places carry SD-134, while §4.13 specifically marks its four edits SD-135. The local explicit markers are sufficient; preserve that distinction at application.
- A05 is equivalent only within the ordered history envelope above. Do not count it as killed, or describe these models as proof of Dispatcher scheduling or admission behavior.

No new `R-GA*`, `R-GB*` or `R-GC*` blocker is asserted. No additional Serious Challenge was found within the delta and its material dependencies.

## 4. Executed evidence, provenance, and limits

All scratch is under `/tmp/ssds80-gate-lift-p2-20b4830b/`. Candidate review inputs were extracted with `git archive 20b4830b`; no executable candidate file was edited in the repository. The prescribed run, from the extracted `qualification/ssds80/models/`, was:

```text
TMPDIR=/tmp/ssds80-gate-lift-p2-20b4830b/tmp /home/samjin/miniconda3/bin/python -B -I run_models.py --seeds
```

Python 3.13.13; exit 0, `seeds: OK`, final `OK`. Deliberate historical/refuted-rule misses in its output are not settled-rule failures.

| Focused module | Cases | Named refutations | Settled misses / missing refutations |
|---|---:|---:|---:|
| `cases_gl_intake` | 45 | 18 | 0 / 0 |
| `cases_gl_offer_mode` | 21 | 4 | 0 / 0 |
| `cases_gl_external` | 16 | 4 | 0 / 0 |
| `cases_gl_adoption_result` | 14 | 4 | 0 / 0 |
| `cases_gl_pem` | 95 | 38 | 0 / 0 |
| `cases_a11_model` | 101 | 31 | 0 / 0 |
| **Total** | **292** | **99** | **0 / 0** |

This run executed **17 unique independently selected mutants: 16 killed, one equivalent within the stated history envelope surviving; zero mutant execution errors**. Each ran against all six focused modules: 4,964 unique mutant/case evaluations. A first harness pass ran the nine R mutants before stopping at an incorrect PEM source anchor; after correcting that harness anchor, those nine were rerun unchanged. Including those repeats gives 26 mutant executions and 7,592 mutant/case evaluations, not 26 independent variants. Each case may compute several readings. Baseline success is not counted as a mutant kill.

The mutation choices and probes were exploratory, selected after inspecting the repair and authority. They are not held-out or preregistered confirmation. Only the one pinned candidate was judged; no candidate repair or survivor was selected by this reviewer. Earlier author/same-family campaigns and the previous review's executions were not rerun or added to these counts. Their wider search history is not reconstructed here.

Scratch evidence: `baseline.log`; `review_mutations.py`, `focused_runner.py`, `focused-baseline.json`, `mutation-results.json`, `mutations.log`, and `mutants/{R01–R09,P01–P03,A01–A05}/`; `review_probes.py` and `probe-results.json`; `delta.diff`. These are reproducible local scratch, not a committed qualification publication. The decisive observations, surviving mutation and claim limits are preserved in this record.

The initial archive command used the wrong working directory and failed before extraction; the root-based extraction succeeded. The optional PEM check initially failed under isolated Python 3.13 because PyYAML was unavailable, then succeeded with system Python 3.10.12 using `python3 -B source/project_engineering_memory.py PROJECT-ENGINEERING-MEMORY.md`: schema 1, five families, zero notices. Models all used Python 3.13.13 as required. No dependency was installed or environment changed.

Candidate `git diff --check cc7117f5 20b4830b` passes. Production tests, package builds and generated-distribution checks were not invoked: this is a review record of a documentation/design-model delta, with no protocol-source, generated or production change.

## 5. Historical applicability and inquiry envelope

PEM was consulted for the recurring qualification/lifecycle question, not as a source of acceptance. Project policy independently designates `main`; it resolves to `af0455753e20ee54a969c844872e29e270007211`. Its memory blob `1561797125622f355f84eb27319f87e8fa4227d9` equals the candidate's; there is no changed candidate overlay. Its root is schema 1, PARTIAL, and still identifies the protocol project. P1's SSDS memory reconciliation has not been performed.

```yaml
pem_basis:
  accepted_project_state: af0455753e20ee54a969c844872e29e270007211
  accepted_pem: 1561797125622f355f84eb27319f87e8fa4227d9
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: Historical evidence for model/prose and real-owner claim limits; current testing authority independently requires the boundary.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No frozen protocol profile or recovery resource is replaced; preservation here follows task scope and current owners, not transfer of the protocol entry's binding.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable public fallback is published or selected.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No router/package repair or regeneration occurs.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No protocol bootstrap/publication cycle occurs.
```

Canonical family metadata for all five families was searched, including summary-omitted/UNASSESSED material; there are no notices or partitions in this root. Bounded historical intake additionally examined attempt 2, its exact three blocker trajectories, the two repair commits and the fresh-check claims. Partial inherited memory cannot establish that no other project history exists. The unchanged base's embedded historical overlay label is not treated as new branch acceptance or as completion of P1. No memory was edited.

Material findings: the three repaired trajectories and A05's disclosed, history-bounded equivalence above; no new scientific result, scientific anomaly or D1/D2 tension was established. This record prepares technical gate evidence from deterministic design models. The examined envelope is the changed realignment lifecycle, binding precedence, required-item integration guard, quotations and local cross-references. It excludes actual scientific datasets, numerical methods, empirical model performance and domain results. No consequential conclusion here relies on accepted D1/D2 scientific authority, so a D1/D2 tension search was not triggered. No product retention/projection change is proposed; the material realized record of this run is reported here with raw scratch routes and its surviving variant.

Not checked or claimed: real SSDS homes/ledgers; credentials/signatures; production Admission, Derivation, Dispatcher, publication or recovery execution; collection-order enforcement in an actual Dispatcher; arbitrary malformed model inputs or all legal ledger histories; full Phase F/G or A10 real-owner requalification; P1 publication; SC-G2's separate reliance amendment; F1 lift, runtime/security/scale qualification, live agents, campaigns or external consultation. No sibling-checkout, network or external-service access occurred. Unchanged portions of A/B/C were not reviewed afresh except where the repair depended on them.

## 6. Decision and mutation boundary

P2's **bounded re-Review passes for candidate `20b4830b`, delta `cc7117f5..20b4830b`**. No blocking repair remains within this scope. The stakeholder still owns P3 acceptance of the plan, G2 revision 5 and A11; P1 and the plan's implementation/qualification prerequisites remain required. This record authorizes no implementation, gate lifting, real-ledger operation, publication or acceptance.

The record was written early with explicitly incomplete provisional verdicts, then refined into this completed decision. It is the only repository file authored by this run. Pre-existing untracked dotfiles/directories were preserved. All other writes were confined to the specified scratch directory. No commit or push was made.
