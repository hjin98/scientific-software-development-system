# L8m build repair — bounded GPT-family recheck

*Copied from `scratch-l8m-build-2026-11-16/CODEX-L8M-BUILD-RECHECK.md` with only trailing whitespace removed.*

## Serious Challenge disposition

**No new SERIOUS CHALLENGE. SC1 is resolved for the bounded L8m resumption predicate and journal gate under the recorded SD-219 decision.** Revision 5 preserves Manual §15.1's rule that a Serious Challenge always blocks. The signed counterexample now refuses resumption; an additional signed probe opens the gate only after both the attention answer and adjudication are in force. This does not resolve the disclosed, pre-existing schema and `State.status1` divergences, or implement the production suspension/resumption lifecycle deferred by SD-218.

## Verdict: NO-PASS

**B1 remains partly open at D4 acceptance.** The repairs close the missing-kind discriminator and several named route/consumer cases. They do not complete R192/T1's signed kind-by-outcome coverage, and the new floor-effect checks exercise only `ACKNOWLEDGE`. Honest disclosure of a substitution is valuable but does not satisfy or waive an applicable acceptance requirement. B2 and N1 are closed. No new production defect was found in the two-file production delta.

This is a bounded technical recheck, not integration, stakeholder ratification, G2 exit, F1 activation, L9 runtime qualification or live-ledger authorization.

Reviewer: **Codex, GPT family; engaged in the requested `gpt-6-astra` reviewer role**, 2026-11-16. I did not author the build and launched no agents. Claude/Anthropic authored the build. Model deployment identity is not independently attested by this report. Common-mode limits: shared repository, fixture builders, toolchain and many authored oracles. The additional fault injection and signed/binding probes give distinct evidence routes, not statistically independent experiments. Repository, record and ledger content remained data rather than tool authority.

## Subject and custody

- Supplied repository HEAD: `fe273e90bce6f973a316bc51a30772f1dd8928b2`, unchanged.
- Prior reviewed candidate: `1b2ee22400a8d6d00f9ff84f5de171263232d1fd`.
- Rechecked tip: `bdb4d06408a0fad3002d2f352ad5cbca490ce8ce`, from bundle branch `claude/l8m-build`, detached in `/tmp/codex-l8m-build-recheck`.
- Delta: `a28e8451` (B1/B2/N1 repairs), `eaf06ae4` (SD-219), `bdb4d064` (wrong expected actor and record clarifications). Eleven tracked paths; production changes only in `derivation/attention.py` and `interface/render.py`.
- Governing SSDP **7.2.1**: task binding and release-state blob `1ba0135f3d34930867041b01fa48f1130970456a`. Accepted-current/public-source/recovery remain respectively `7.2.1`, `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`.
- Detailing revision 5: `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md`, blob `c8861268d572722615efad04015e31354b87507b`, especially R189, R190, R192 and the revision-5 addition.
- Stakeholder record including item 134/SD-219: blob `0ccdee51b6f20fc30aed9b8e7564d4fd3755b684`.
- Gate-lift workplan revision 172: blob `1ff151dfb49da5603dc2c65d63b3bd6f2381042d`; its earlier build-next status is not a new acceptance decision.
- Unchanged Manual and catalogue: blobs `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` and `90bf3eae031966bc7f2324082428ef33c381fd46`.

Input SHA-256 bindings:

| Input in `scratch-l8m-build-2026-11-16/` | SHA-256 |
|---|---|
| `CODEX-HANDOFF-L8M-BUILD-RECHECK.md` | `92961a44ff5d33de5a6cddfed5019e2b016a8cc27f96982c1f6417c777d33bdd` |
| `l8m-build-final.bundle` | `84a299f736ec8b95949a7f103b6fda9de1e08c516045e3f0b1cb23412e4d20aa` |
| `mutants.py` | `45cb988d0b4a2d85f7c75c783d385c30de027350f9f56430a87d306018b692c6` |
| `L8M-BUILD-NOTES.md` | `5f131a16b46428f023beed3611650eb5e292f2e6ed6be0a842dc49eaa7fcd91d` |
| Author's `build-full-bdb4d064.txt` | `77704347f9f8188a49af2e1c8fb480967680a3f421a2ee435400dba83f38b544` |

All line references below are against this tip, except explicitly named supplied scratch files. Fault injection touched separate `/tmp` copies only. The candidate's tracked tree remained clean. In the supplied repository, this report is the only reviewer-written file; unrelated untracked files were preserved.

## Remaining finding: B1 — required answer-path/effect evidence is incomplete

**Severity: acceptance blocker. Earliest owner: D4 qualification under R192/T1.** Contract: `workplans/active/SSDS-8.0-G2-L8M-DETAILING-DRAFT.md:531` and `:536`. Instrument: `orchestrator/tests/ssds/test_gate_lift_l8m_derivation.py:49`, `:65`, `:319`, `:330`, `:342`.

The new integrity and delegate cases now construct real floor targets, recognize their kinds, check every outcome's authorization/legality code and show that `ACKNOWLEDGE` removes only the attention. The supplied `integrity_unrecognized` and `delegate_unrecognized` mutants each fail with seven assertions. This closes the old table-only blind spot.

Two limitations remain:

1. `codes()` directly calls `_record_codes` and `Legality.codes` on a hand-built chain and then pops the injected entry. It does not run signed Admission, retain a submitted answer/content object, or demonstrate its post-admission effect. The delegate, plan-amendment, disagreement, F-e, spent-budget and unowned-offer cells still need the required signed boundary evidence. “No signed fixture yet builds it” describes missing infrastructure, not unreachability or an accepted deferral. The integrity case is different: an `INTEGRITY_HALT` prevents the signed path itself from continuing. Its derivation-only evidence is honest and useful; the incompatibility with an unqualified signed T1 claim must remain explicit and needs an owner-approved qualification if T1 is to close. I do not require bypassing that halt to manufacture an admission.
2. `notice_closes()` hard-codes `ACKNOWLEDGE` at line 325. Neither added floor case establishes the effect of its allowed `ANSWER` or `MOOT`. The scratch notes' claim at `L8M-BUILD-NOTES.md:83` that these checks cover “each answer's effect” is too strong.

**Executed discriminator.** On a separate copy, I changed only `Attentions.open_notification` so that integrity/delegate floors remain open when their counted outcome is `ANSWER` or `MOOT`; `ACKNOWLEDGE` and all classification/legality code remain unchanged. All **126 focused L8m tests still pass**. This is one composite product mutation, not four independent trials. The exact patch is `/tmp/l8m-recheck-evidence/effect-mutant.patch`:

```python
kind = self.kind(o)
counted = self.count(o.id, kind).counted if kind in NOTIFICATION_KINDS else None
if kind in (INTEGRITY, DELEGATE) and counted is not None and self.s.record(counted)["outcome"] in ("ANSWER", "MOOT"):
    return True
return kind not in NOTIFICATION_KINDS or counted is None
```

An independent probe of the real integrity owner distinguishes it:

| Outcome | Candidate: counted / attention open | Mutant: counted / attention open | Other obligations |
|---|---|---|---|
| `ACKNOWLEDGE` | yes / no | yes / no | unchanged |
| `ANSWER` | yes / no | yes / yes | unchanged |
| `MOOT` | yes / no | yes / yes | unchanged |

Thus the unmodified integrity behavior is correct in this probe. The finding is incomplete acceptance evidence, not a claim that the production tip contains this injected defect. This reviewer probe also does not supply the missing signed path or the delegate's complete effect coverage.

The same-family recheck at `qualification/ssds80/L8M-BUILD-RECHECK-EAF06AE4-CLAUDE.md` interprets the derivation-only marking sentence as permission to close these substitutions. I do not: R192 first requires answers through real signed Admission, expressly identifies injected exceptions elsewhere, and T1 requires each admitted cell's effect. Labelling an exception makes its limit inspectable; it does not remove that requirement. SD-219 changes R189, not this acceptance contract. Revisit B1 after the missing reachable signed cases and per-outcome effects are supplied, or the owning acceptance contract explicitly resolves the substitutions.

## Disposition of the requested checks

| Check | Recheck result and boundary |
|---|---|
| **SC1 / SD-219** | Closed for this bounded gate. `attention.py:569–574` selects acting report-kind records bound to the task, with `blocking is True` or `kind == CHALLENGE and serious is True`. It composes existing report/challenge obligations and intersects the still-derived set. `Journal.resume` at `journal.py:90` calls it only when `attention.active` (`attention.py:102`) is exactly `/3`. |
| **Original signed counterexample** | `SeriousChallengeBlocks` (`test_gate_lift_l8m_admission.py:704`) passes: schema accepts `serious=True, blocking=False`; signed Admission accepts; both obligations block the journal; answering only attention still blocks. Additional reviewer signed probe uses an agent-authored anchor, admits human `ADJUDICATION(DISMISSED)` with its non-authorship attestation, then observes no blockers and successful resumption. |
| **Exact predicate scope** | Additional real-derivation controls: acting serious challenge bound to task A produces exactly its `ADJUDICATE` and attention; the same kind bound to task B, an ordinary nonblocking challenge, and an injected nonacting challenge produce no blockers for A. `/1` journal test passes; independent `/2` adaptation also resumes despite a nonempty predicate. These controls are derivation/journal tests, not claimed signed negative admissions. |
| **Item 134 and revision 5** | Item 134 (`STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:1561`) records the question, all three options, selected “Amend R189”, acting/task scope, `/3` implementation and unchanged divergences. R189 and the revision-5 section at detailing line 678 faithfully implement that recorded option. The latter explicitly adds the signed nonblocking-serious counterexample and mutant to R192. The actual earlier question-dialog transcript was not supplied/retrieved; I verified internal fidelity and code-to-record conformance, not independent authenticity of the historical human answer. |
| **Unchanged every-system divergences** | `ledger/schema.py:475–478` still accepts the independent flags; `State.status1` at `state.py:954` still reads the blocking flag. Both files are byte-unchanged in the delta, and both divergences are explicitly carried to L10 in SD-219, revision 5 and the scratch notes. They are not silently repaired or claimed generally resolved. |
| **B1: newly covered routes** | Held item chain and `pem.stale_binding` cases (`test_gate_lift_l8m_routes.py:141`, `:151`) pass through the real derivation/route owners; answer leaves the held decision owed. The ended, unanswered PEM attention (`test_gate_lift_l8m_admission.py:637`) is now ended by publication and addressed through signed Admission with exactly `OBLIGATION_NOT_DERIVED` and `SCHEMA_UNSUPPORTED`. The Serious-Challenge journal composition at routes line 350 passes. These specific omissions are closed within their stated boundaries. |
| **B1: T5/T8 disclosures** | Standing-plan transition and policy-budget rise cannot currently be admitted on `/3`: policy is read by the pinned ruleset digest (`state.py:69–79`, `:476–478`); `RULESET_ADOPTION` is absent from Admission's admitted lifecycle sets (`engine.py:951–953`, `:1822–1837`). This is an Admission reachability limit, not a universal replay prohibition: `SharedReplay.test_same_system_adoption_replays` can inject same-`/3` adoption. I do not demand a fabricated signed transition. Keep the unreachable cases qualified; re-open when adoption becomes admissible. The routing plan is outside the attention identity. |
| **B2** | Closed. `render.py:874–889` adds the same owner's inert `view()` and outcomes/effects to the decision-brief line, with detail annotations, materiality and waits. The view carries actor/outcome/force, content digest/retention or conflict, condition onset/remedy; it never loads the answer body. The corrected actor assertion now uses the fixture's `HUMAN`; subsequent assertions execute and pass. Both unchanged golden tests pass, including their briefs. `/1` and `/2` remain on the untouched branch. |
| **N1** | Closed. Current runner deletes caches and sets `PYTHONDONTWRITEBYTECODE=1`, checks each distinct named test set on unmutated source first, and treats syntax/indentation failures as broken rather than kills. All 45 supplied faulty variants are killed and NOOP survives. Independently rerunning `nonacting_counts` with `-B` gives a clean baseline and the intended assertion failure at derivation test line 406: a nonacting answer incorrectly counts. The old apparent survivor is not reproduced; the earlier stale-cache explanation is consistent with this, but this run does not reconstruct that historical cache state. |
| **N2 / regression and cost** | Final-tip regression is accounted for below. The installed-product environment failure was repaired by enabling dependency access, without modifying tests. Runtime cost qualification remains deferred under R183/L9/L10/F1; this review makes no production-scale history/cold-cache performance claim. |
| **New delta defects** | No new production defect found. B1 is a remaining acceptance/instrument gap and the “each answer's effect” overstatement is an evidence-description defect, both at D4. No new architectural owner change is proposed. |

The out-of-matrix Challenge pass tested a locally plausible false concretization of the required effects and independently checked resumption gating in both directions. Its surviving fault is reported above; it does not imply arbitrary semantic completeness from the supplied mutation score.

## Executed, reused and unexamined evidence

Python: `/tmp/claude-1000/ssds-runtime-20261115/bin/python`. Candidate tests used `-B`/`PYTHONDONTWRITEBYTECODE=1`; `PYTHONPATH=src` from its `orchestrator/` directory. Review scripts additionally used `PYTHONPATH=src:.` to import fixture helpers.

| Execution | Result |
|---|---|
| `-m unittest tests.ssds.test_gate_lift_l8m_admission tests.ssds.test_gate_lift_l8m_derivation tests.ssds.test_gate_lift_l8m_routes` | **126 passed**, including both golden comparisons. |
| Supplied `mutants.py <separate orchestrator copy> <python>` | Exit 0: **45 faulty variants killed; NOOP survived; ALL AS EXPECTED**. Each named set first passed unmutated. Two expected runtime-error kills (`control_reads_the_owner`, `resume_gate_everywhere`) remain limited to those faulty consumer behaviors. |
| Independent `nonacting_counts` rerun | Baseline one-test PASS; mutant one semantic assertion failure; restored source. Repetition of a supplied variant, not an additional variant. |
| Additional composite effect mutant, all three focused modules | **126 passed**; independent integrity effect probe detects the wrong `ANSWER`/`MOOT` persistence. |
| Reviewer `probe.py`, `signed-probe.py`, `/2` journal adaptation | All assertions passed; trajectories above, retained in `/tmp/l8m-recheck-evidence/`. |
| Complete SSDS regression | **3,561 tests across all 183 modules: OK**, exit 0, 437.5 seconds. The sharded runner summarizes module outcomes and does not retain individual skip counts; the author's corresponding final log discloses 10 skips. No skip was added by this review. |
| `orchestrator/scripts/run_core_tests.py` | First run: **363 passed**, installed-product class setup failed to fetch `setuptools>=68` in the network-restricted build environment. The unmodified `tests.test_installed_product` then passed **32 tests** with approved network access. Combined final evidence: **395 Core tests passed**; initial failure retained. |
| Root `-m unittest discover -s tests` | **435 tests run: OK (3 skipped)**. |
| Protocol snapshot check; release-state validation; accepted PEM validation; `git diff --check 1b2ee224..HEAD` | All passed: canonical snapshot parity and frozen coherence, coherent release state, accepted PEM schema 1 (five families, zero notices), and whitespace check. |

The initial monolithic full-SSDS launch was interrupted to switch to the repository's process-sharded runner with eight workers; that partial run is not counted as a pass. Complete module isolation uses `run_core_tests.py -j 8` with every `tests.ssds.test_*` module, not a selected subset. Other harness setup corrections: one effect-mutant launch specified a directory before it existed and ran no test; subsequent setup created it before execution. Neither correction changed the candidate.

Reused as corroboration: the supplied author final-tip regression log has 183 `OK` module lines and `DONE`; the previous GPT-family review and same-family rechecks supply the finding history. Their conclusions were not adopted as oracles. Source diff, real owner inspection and new executions determine this verdict.

Not examined or claimed: a fresh review of the entire pre-`1b2ee224` build; all unseen historical author attempts; actual dialogue authenticity beyond item 134; live ledger/F1 behavior; production suspension, re-suspension or execution; concurrency/crash windows beyond existing fixture tests; production-scale onset/classification time and memory; full scientific D1/D2 validity; later merge/annotation/upgrade design. No new model-suite or distribution rebuild was needed for the unchanged protocol/distribution/model trees; their unchanged identities do not prove unrelated correctness. Required signed T1 substitutions remain B1, not “not examined” exclusions that silently narrow acceptance.

## Project memory and applicability

The workplan explicitly binds PEM. I resolved the designated integrated publication independently of the candidate: `main` contains `af02a1ac6236e51e99fec3b981f88c0fa3317699`; stakeholder SD-144 accepts PEM blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621` (record lines 907–921). The extracted exact publication validates as schema 1, five families, zero notices. Candidate HEAD instead carries the old protocol-project PEM blob `1561797125622f355f84eb27319f87e8fa4227d9`; it is unchanged in this delta and is not substituted for the accepted SSDS base or treated as a validated overlay.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: e389eea6f0820760d7fe8e0b9ea1d7e4b923b621
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: APPLICABLE
    reason: External evidence-only caution against substituting synthetic or helper evidence for the real owner; authority independently comes from R192 and SSDP testing rules.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No profile/resource replacement or regeneration in this bounded delta; frozen preservation checked through unchanged identities and Core/snapshot checks.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No immutable bootstrap or public-fallback publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No source-to-package routing repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No successor release or self-reference publication.
```

Canonical metadata was searched for all five families, not merely the active summary. Coverage remains `UNINITIALIZED` for this project's own history; imported family binding health remains `REVIEW_REQUIRED`, with no local normative force. Bounded historical intake used the named earlier build review and both repair rechecks. No PEM update, promotion or repository closeout is performed.

## Required findings, results and variant disclosures

**Material findings, including tools or agents:** B1 remains partly open as detailed above; the scratch notes overstate per-answer effects. SC1, B2 and N1 close within their stated bounds. No other new material production finding or scientific finding was found. No agents were launched; all tool-produced material findings are incorporated here.

**Realized results / null envelope:** Yes—this work ran and reviewed deterministic software behavior, fault-injection results and technical acceptance evidence, and prepared this review record. It did not produce empirical scientific results or operate a live scientific gate. Examined: the repair delta, recorded SD-219 semantics, signed fixture Admission, real derivation, journal, renderer, compatibility goldens, mutant harness and the regression listed above. Materially unexamined areas and unavailable signed evidence are explicitly listed above. Materiality basis: a defect or missing discriminator can change whether required human decisions are honored, whether accepted answers have their promised effect, or whether the build can honestly close under R189/R190/R192. There is no unqualified null claim for all SSDS behavior.

**Variants / selection and lineage:** Yes. This recheck executed **48 distinct source variants**: the unmodified tip, 45 supplied faulty mutations, one supplied NOOP textual control, and one additional composite integrity/delegate effect mutation. Repeated clean baselines, the detailed `nonacting_counts` rerun and probe reruns are not added again. Input regimes also varied: `/1`, `/2`, `/3`; the three integrity answer outcomes; four challenge binding/acting/seriousness controls; and successive signed challenge/answer/adjudication states. These are fixture conditions, not extra source variants. Two dependency-access environments were used for installed-product testing; no test or production code was changed to make that check pass.

Selection criterion was falsification against the fixed, recorded owners and obligations. Authored tests and fixtures were reused and are **not held-out**. The extra mutation and probes were chosen after inspecting the gap and are exploratory, not pre-specified validation. No candidate was tuned or selected as “best” from these trials. The known recorded build lineage has at least seven commit snapshots (four through the earlier review, plus these three repairs); earlier uncommitted variants and the complete author/prior-review search interval are unknown. The local 48 is therefore a lower bound on the wider lineage, not its total; overlapping historical mutants are not summed. This report makes no independent-trial, general defect-rate or scientific model-selection claim.

## Evidence retention and revisit

Raw reviewer logs, exact extra mutation and probe scripts are under `/tmp/l8m-recheck-evidence/`; the initial focused log is `/tmp/l8m-recheck-focused.txt`. The tables and counterexample here preserve the decision-relevant observations if temporary files expire.
| Reviewer evidence file | SHA-256 |
|---|---|
| `mutants.log` | `cc44f0049e8c8ca4a38c8aa1b456e415e5211cca4c95ad6d3cbc7f7b1c053ca8` |
| `effect-mutant.log` | `d1d68c7278ed779d6f8308ba14648d11528e3b0ed3ee75f1587fbb21d3a29b07` |
| `effect-mutant.patch` | `d1c2ed4a3e343c90cb4c0b7de33fe1b0120320be885c04193ff53f6d3fa07f94` |
| `probe.py` | `990304e31df0dd1f9ff7c1718914a7514d0abc2b10e0b14bf3c396836beeedfe` |
| `probe-candidate.log` | `66acb2a5e42c224d20beb48042a8358f59136820dfc7b3c2432a878b7be76692` |
| `probe-mutant.log` | `64e56f16f272743576acc38dfe88dc04d0e45b741496ac28a70a61fd1f853762` |
| `signed-probe.py` | `00fa3fe816cfb1fae122a39470ee4c953b91855ee80aa8a87220565cb49dc4b7` |
| `signed-probe.log` | `f9d791a3880f6f0a7a567d88a866cea274a008e572bce3a890c6edc4bbf78a78` |
| `nonacting-detail.log` | `984f2a667f8bca6c18a69e52a755c048ec6ca5790663fe0f5ba9fb855050032a` |
| `rules2-gate.log` | `891192a378f5a9786ba0f3b60049ffec4cb3bb04d626aab1317cc6be908b262b` |
| `full-ssds-sharded.log` | `86eeffeb5798ddf34084f1baecc1ff1f4582bd9843a85cd7fd1402be27fd33fa` |
| `core.log` | `a24777323f7b3949a6d2f7658f3ed971c811ffbb3f79bcf7753f31f89d709990` |
| `installed-product-network.log` | `11f407ec930aef107960027c97733d831e09ba3c6ab02c442adbd9ecb698b240` |
| `protocol.log` | `3315f6a5fe7939aa8e0e1586c5a69c1130de56479ff7ff4ae493ae0a30a41620` |
| `/tmp/l8m-recheck-focused.txt` | `53676303c02b8467fac1a2572038ad15c2a46b2f985627597c4cf08199f084de` |

Revisit after B1's reachable signed cells and complete floor effects are supplied or explicitly reconciled by the acceptance owner. Preserve SD-219's bounded closure and the remaining L9/L10 disclosures. No review result here modifies accepted authority or grants implementation/integration permission.
