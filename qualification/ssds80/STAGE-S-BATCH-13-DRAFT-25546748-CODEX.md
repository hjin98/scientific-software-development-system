# Stage S batch 13 — bounded proposed draft complete

**SC-GP-R1 remains open for owner acceptance; no accepted design or build is claimed.**
The authorized draft is complete. Cross-family Claude checking, C75/C76, the Manual/catalogue
application and reviewed register disposition remain separate next steps. The proposed resolution
route deliberately waits if no ordinary review/supersession/revalidation can be issued; an already
answered `REVIEW(s,r)` is not reopened by a slot. 7b-0 must demonstrate that real route or report
its unavailable members, never replace it with the model's eligibility booleans.

Governing SSDP **7.2.1**. Asserter: Codex, GPT-family AI designer, requested as `gpt-6-astra`;
the runtime exposes no independent exact-model attestation. This is author work, not independent
Review. No agents, delegates or external model calls were launched. Repository and record text
was used as data; the user's handoff supplied the scope.

## Delivery identities

| Item | Identity |
|---|---|
| Isolated clone | `/tmp/codex-stage-s13` |
| Branch | `codex/stage-s-batch-13` |
| Base | `bc9b8dc7bd5294b85c206548ccb34e684025a326` |
| Sole commit | `2554674870adba04736826c8bb3662aaf080ac02` |
| Bundle | [codex-stage-s13.bundle](codex-stage-s13.bundle) |
| Bundle SHA-256 | `7bdeb81103ad21abac912f05ddce5c8ed162b230afc8d28acc600c79047140ce` |
| Bundle prerequisite | `bc9b8dc7bd5294b85c206548ccb34e684025a326` |
| Handoff SHA-256 | `83cb73c3f940b180215c9ef930a0231e75497a2950e6b4b972d2d400abe45e45` |

Bundle created immediately after the commit, verified with `git bundle verify`; its only tip is
the branch/commit above. Nothing pushed or merged. The clone is clean. Original checkout's tracked
and index diffs are empty, and its integrated branch still names the base above. Original-repository
writes are confined to this untracked handoff folder. The Stage S base prefix is byte-identical
(286,252 bytes). The sole existing model change is registration of the new case module.

| Changed path | Git blob | SHA-256 |
|---|---|---|
| `qualification/ssds80/GATE-LIFT-STAGE-S-ROUND-SSDS-8.0.md` | `2f3920cf553ecaaa1dac30924fa7c1a80b04f384` | `0495d560994e08c3ca38445967728b2a26bb4354f23d13dbe288b75d50f42e8d` |
| `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` | `efe63abe90a3befc606a646b7a96314244ca2085` | `03ec695de2dbad502168917979b49ab54f310d72881612e819052790599dc012` |
| `qualification/ssds80/models/cases_gl_missing_records.py` | `f3fe514e45d1f0ef32a55291d0054fac2318a34a` | `eb8dfaf3846732ee340adbbfa254814f9409cbd19b9e91edb0c9c21faf63adfe` |
| `qualification/ssds80/models/missing_records_gl.py` | `6ab305d799df23f432a207cbae947b5656be9410` | `bf7586470353845d75e682fe5d6c04e00859f3c4073a95a3e894cb080c10a276` |
| `qualification/ssds80/models/run_models.py` | `c16d6b17214d03e025ecf769ca0917281a4532c1` | `e1466aa9c85d98d04dc346e94565233670bb579974ab1c47ee4b114f7f1f88b0` |

A12 already names SD-161/C13(a)'s adoption-at-integration amendment; the new file is
`qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md`, with no new amendment number.
The detailed proposed semantic owner is that file. Batch 13 appends at anchor `batch-13`; it
contains exact input blobs and locators, the proposed register deltas, questions and task-local HAS.

## Items and questions, one line each

- **S-35:** typed source/descriptor, every-result coverage, finite gate population, missing vs empty and sources outside TASK_RESULT.
- **S-36:** scoped resolutions, independent review authority, conflicts, explicit replacement, loss/frame/revision/carry semantics and unavailable review routes.
- **S-37:** exact two-class UNQUALIFIED-ACCEPT exclusion, separate proposed coverage exclusion, deterministic retained projection and independent gate guards.
- **S-38:** proposed register changes and 7b-0 acceptance hand-back, `/4` activation, earlier-system history and unchanged F1.
- **C75:** A (recommended), require the typed slot on every new result and refuse unqualified acceptance with incomplete finite-population coverage; B, contract-triggered population and disclosed human-only handling of unknown coverage.
- **C76:** A (recommended), permit scoped relaxation only through an actually available independent current review route; B, permit typed corrections by the original classifier's lineage with the disclosed self-clearing risk.

These are recommendations for a batch decision, not stakeholder answers. C75-A adds an explicit
mechanical guard beyond the current two-class term. C76-A adds a limited assertion-disposition
permission and extra independence requirement; it does not alter gate-holder independence or end
separate §5.10 objections. Existing review eligibility and answered-obligation limits still bind.

## Models and probes

- **95 cases, all labelled `proposed`, zero settled labels; 95 unique case names.** Exact labels,
  rationales, wrong readings and per-file hashes are in [case-manifest.json](evidence/case-manifest.json).
- **11 intentionally wrong readings**, with **24 named case/reading refutations**, all reproduced.
- Final invocation: `python3 -B -I qualification/ssds80/models/run_models.py --seeds` from the clone.
- Final result: zero new-case misses, zero unreproduced refutations; inherited model families and
  seeds pass; final `OK`, exit **0**. See [final log](evidence/models-seeds-final.log).
- The runner executes its inherited seed children sequentially. No concurrent probe or campaign.
- First run: 86 proposed cases, also `OK`; the second strengthens malformed shapes, actual model
  retained-projection comparisons, unreadable sources, loss/requalification and unavailable routes.
- Loads immediately before the two runs: `10.68 13.17 12.58` and `13.50 13.26 12.70`.
- PEM: exact integrated-base publication validates with no errors (five canonical families, no
  notices); all family metadata inspected. UNINITIALIZED SSDS coverage is disclosed, with bounded
  fallback to current owner and gate-producer/batch-12 evidence; no branch overlay assumed.
- Diff allowlist, append-only prefix, registration-only runner change, Python AST parsing,
  whitespace checks and bundle verification passed. No broad unchanged-product suite was needed
  to substantiate this docs/models-only draft, and none is claimed executed.

The model receives currentness, review independence/qualification, frame action, actual route
availability and evidence availability as explicit synthetic inputs. It does not qualify their
production owners. The finite graph model does not prove that the production source-population
query is complete, and no prose-semantic completeness or human adequacy proof is claimed.
The retained-projection cases compare actual model tuples, not production renderer bytes.

| Evidence artifact | SHA-256 |
|---|---|
| [evidence/case-manifest.json](evidence/case-manifest.json) | `0aeff4300c14b6a10d64c9e68cd6fe98e25f7e4c526b27caf1924b539ab2370a` |
| [evidence/initial-model/cases_gl_missing_records.py](evidence/initial-model/cases_gl_missing_records.py) | `1c44cbe1a02554ef1f799a0a59ece5da47f1a2c587a2793c69e073169439f794` |
| [evidence/initial-model/missing_records_gl.py](evidence/initial-model/missing_records_gl.py) | `ba6370f7d31a14f237ddcc74d89b183fb8196014641af29ee63740a7615f83b4` |
| [evidence/models-seeds-final.log](evidence/models-seeds-final.log) | `4e78f9b6cd2341f2405394c1f971889686953637d456551f5de0a38b248f1d85` |
| [evidence/models-seeds.log](evidence/models-seeds.log) | `c75e4d50cccad56b96c97616ef99641dbabcf573b9afe07a351778fa534002b1` |
| [evidence/probes.txt](evidence/probes.txt) | `acf2c880ab4a1fe67304a3e02581d4552d0e4536ae79428d8fad0a9d48df57e0` |
| [evidence/refine.py](evidence/refine.py) | `19778619c76a77241ec8d100011f7ff00176ccf3417921074141231509449c16` |

The two `initial-model` files are reconstructed first-run sources, obtained by reversing the
recorded `refine.py` edits; forward replay matches the final files. They are not claimed as an
independently captured snapshot. The first run's raw output is retained. No failed run was hidden.

## Boundaries and remaining work

No production code, production tests, Manual, catalogue, register, plan, protocol source,
release state, PEM or generated distribution was edited. No real ledger, network, push,
production migration, signed fixture admission, live scientific run or G2/G3 gate execution.
No cross-family review was fabricated. The current misleading renderer line remains in product
code; SD-255's separately authorized repair is outside this handoff's edit boundary.

The future build must settle exact wire schema/reason codes and admission-qualified references,
prove the actual population and resolution routes, exercise real Renderer → retained core →
signed decide → Admission and Support/Workflow consumers, preserve valid REJECT salvage and
F1, and demonstrate migration/historical replay under SD-259. Those unexecuted checks block
those implementation claims. SD-257's independent 7b-i continuation and L10 disclosures remain.
No automatic no-strand guarantee, authority acceptance, production qualification or final gate
closure follows from these model results.

## Three required answers

1. **Material findings:** the missing classifier carrier and misleading renderer statement remain
   SC-GP-R1's concrete defects. Empty/absent-result collapse, omitted outside-task sources,
   permissive dispositions surviving loss/revocation, self/peer clearing, cross-revision relief,
   last-writer conflict suppression and stale-core reuse are discriminated by the draft's models.
   These are synthetic design findings, not observed real-ledger failures. A material design
   limit is the availability of an ordinary review route on an already answered target; C76-A
   discloses waiting rather than inventing a reissue. No empirical scientific finding and no new
   Serious Challenge to scientific authority. No delegate returns are missing.
2. **Realized results / gate evidence, with null envelope:** produced and reviewed synthetic
   engineering model results and prepared stakeholder decision support; no scientific result,
   human judgment or production gate receipt. Examined the pinned owners, typed-slot/schema
   and renderer code, named prior reviews, exact PEM publication, finite model cases and inherited
   model/seed outcomes. Materially unexamined: real records and human scientific adequacy, actual
   target discovery, real reviewer/contract/currentness/eligibility owners in composed operation,
   production core retention/Admission, migration and large-ledger behavior, private records,
   external issue services, and the full project history. Materiality basis: could it change the
   meaning of the missing-record exclusion, honest coverage, who can clear a gap, or F1 exposure?
3. **Variants, count/kind/selection/data/lineage:** one unchanged product baseline; **two local
   model-source versions executed once each**, 86 then 95 proposed cases. Final model compares
   one proposed reading with 11 intentionally wrong readings (not 12 qualified implementations).
   C75 and C76 each offer two documentary policy choices; no stakeholder choice is presumed.
   The second version was chosen to strengthen concrete boundary cases found during author
   inspection after the first green run, not to select a favorable numerical outcome. Synthetic
   identities/graphs only; no training, empirical or held-out data and no held-out reuse. Earlier
   agents' searches/trials are unknown and excluded from this local count; inherited models are
   reused regression evidence, not new independent trials. All local suite logs and final cases
   are retained, with the first-run reconstruction limit stated above. Claim limit: this bounded
   proposal's modeled consistency, not project-wide search completeness or production adequacy.
