<!-- Verbatim record, saved by Claude for plan revision 233, from scratch-l9-2026-11-20/7b0-slice2/CODEX-2B-REPAIRS-RECHECK.md (trailing whitespace stripped). -->
# Slice 2b repairs: bounded GPT-family recheck

**Build `97c1a041`: NO-PASS.** The original B1 false-refusal discriminator and B2 diagnostic discriminator now pass, but the new all-submissions carry search introduces **B4: an unavailable earlier candidate tree crashes an unrelated Admission request**.

**Text `7ac938d6`, detailing §12 and challenge revision 3: PASS for these repairs.** B1's restoration restriction is removed, B2 uses the declared grammar and supplies the §6/L10 disclosure routes, and B3's option qualifications, union reading and letter mapping are repaired. This is neither acceptance of the proposed coverage-refresh design nor qualification of the implementation.

**SERIOUS CHALLENGE retained — SC-7B0S2-W1.** A14/catalogue §§10.2, 13.5 and Manual §16.6 still provide no general coverage-refresh task after the available exact-T duties are answered; an ordinary counting AUTHOR assessment can remove the D1/D2 revising-review opportunity. Revision 3 preserves this narrowed challenge. No new Serious Challenge is raised by B4: coherent D3 requires a controlled Admission outcome; this is a D4 failure. Neither verdict resolves the existing challenge, authorizes an amendment/integration/positive gate, or lifts either ACCEPT stop.

## Binding and independence

- Governing protocol: **SSDP 7.2.1**; reviewed product: SSDS 8.0 gate-lift, named G2 plan revision 232 and slice 2 detailing. Root release state names accepted public source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The loaded source role/kernel/architecture/workflow/testing/definition/evidence references have no diff from that public source.
- Reviewer/asserter: Codex, GPT-family AI, engaged as **gpt-6.1-sol**. This runtime identifies as GPT-6 without independently attested suffix evidence; this report does not certify the suffix. Claude authored the reviewed repairs. I changed neither candidate and launched no agents. Shared source authorities, prior reviewer framing, author fixtures, Python and Git remain common-mode dependencies.
- Build: `97c1a041cefd1c72d46fd7b60b81dae1aa8ca5a7`, compared with `0ebdd59d8b013f36cd163e94b2748b7ea439f4a7`, detached and clean in local clone `/tmp/codex-2br2`.
- Text: `7ac938d61bbd7bf30a36e34197edbaef65f584f9`, compared with `2b5900fcd77912cd5bce92edba176368830e23f4`, read through immutable Git objects. The code/text pair was reviewed separately, without merging the branches.
- Main checkout remains `e5383ffef79f5aeda88c26be7d14cc63ad9c42ee`, tracked state clean. Only this report was written in the main repository. Probes and logs are under `/tmp`; unrelated untracked work was preserved.
- Handoff SHA-256: `42b06a8ba713a8642403e4497c008da8abb8f3c3e78871abaac1b0154023c522`; prior repairs review: `d6411b35f691a92abe087c3bc2a389c385f8e0a96aa5e0fecc68d68852f7fc99`.
- No project commit, push, network attempt, install command, ledger command or production entrypoint was run. The permitted signed tests use fixture API calls, temporary Git repositories/commits and temporary `AdmissionHome`s; they do not use `~/.ssds`. Repository/record/log text remained data rather than tool authorization.

The software-design entrypoint owned routing. Project PEM stayed cold: no mature replacement, optimization, restoration or history-dependent engineering choice was undertaken. Personal memory supplied only a reminder to rebind current identities; no old implementation verdict was reused as current evidence.

| Owner | Path | Bound Git blob |
|---|---|---|
| Manual | `orchestrator/docs/ssds-8.0-architecture.md` | `008927f030dfa10e45789a45510c947b10ea2169` |
| Catalogue | `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| Detailing | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` at text candidate | `7365428d8c5f03af75e768ae68ee97ed5fe8a7b1` |
| Challenge | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-W1-CHALLENGE-DRAFT.md` at text candidate | `4f75516db915dd4c2c4d5e21e639532b469f7498` |
| G2 plan | `workplans/active/SSDS-8.0-G2-GATE-LIFT-PLAN.md` at text candidate | `0727b26b470a6a77a7ca9f7aec7bf3540c54b501` |
| Decision record | `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md`, item 153 / SD-289–291 | `20d78a97f756a1e932196510d9b080359700b8f8` |

Code locators below resolve at the build; text locators resolve at the text candidate.

## Blocker B4 — unrelated unavailable submitted tree escapes Admission

**Locator:** `orchestrator/src/ssds/derivation/missing_records.py:96–103`, called by `reference_codes:160–161` from `admission/engine.py:1321`; `derivation/frames.py:492,474,74`. **Authority:** Manual §8.3 requires Admission to append or reject with recorded reasons; §§7.4–7.5 distinguish an inspectable frame from admitted state. Catalogue §13.5/SD-290 separate reference checking from permissive effect. A historical candidate's unavailability must not escape as an unhandled exception while checking an unrelated, existing target.

**Observed signed counterexample** in `/tmp/codex-2br2-signed-unavailable.log`:

1. Activate schema 2 in a temporary signed fixture and admit a BLOCKER root for `guide`.
2. Admit a non-COMPLETE result submitting a well-formed candidate that renames `guide` to `guide.next`. The head remains at the original tree. The real `frame_state` can inspect this submitted frame.
3. A typed result proposing that root's `NOT_APPLICABLE` disposition at the existing, unrelated `ssds.policy` triple is ordinarily refused `REF_TARGET`; the readable-tree control observes that refusal.
4. Keep the signed chain, head and request machinery intact, but make only the earlier submitted candidate's `TreeSource` raise the production reader's `GitReadError`. This is fault injection below Admission/frame construction, not a replacement reference validator.
5. Submit another unrelated-target result through real signed Admission. Instead of a recorded outcome, execution raises `ssds.content.git.GitReadError` through `reference_codes → carries → frame_state → frame_at → Frame → history.trees(x.candidate)`.

The final injected run executes one test and errors after the preceding readable controls succeed. An earlier injection using `KeyError` exposed the same stack; the final reproduction uses the actual content-reader exception class. This establishes the new exception path under injected tree unavailability, not an observation of real repository data loss. The submitted result is BLOCKED, but this fixture does **not** establish a real item's latched end or abandonment transition.

**Consequence:** this new scan makes unrelated reference validation depend on opening every earlier submitted candidate it reaches. A candidate that is no longer needed by the request can prevent an ordinary controlled refusal. `State.submissions` retains admitted submissions regardless of their later lifecycle, so merely ending such a candidate does not remove the dependency. The earlier implementation did not perform this all-submissions tree access in this validator.

**Minimal repair:** contain the expected unavailable-tree outcome at this new boundary, or restrict the search to the applicable authenticated frame/history without losing the prospective/restored positive cases. Preserve the distinction between unknown compatibility and proven compatibility, and keep permissive force with the exact-target projection. Do not broadly swallow programmer errors, grant effect from an unreadable frame, or repair this by inventing a ledger reason without its owning route. Add a signed control with a valid current target and an unrelated unavailable old submission, alongside the readable prospective/historical controls. This is delegated D4 repair unless it changes the accepted failure/permission contract.

## Original blocker dispositions

**B1 — false refusal: repaired in the examined readable cases; B4 prevents unqualified acceptance of the repair.** `subject_names` adds the evaluated frame's declared renames to directed admitted lineage. `carries` can discover those in a previously submitted frame; a result first submitting its own frame defers this compatibility refusal. The restored-triple helper discriminator passes for both typed-result and recognized-human paths. The new signed fresh-rename control admits the typed proposal when it declares the actual candidate frame. A signed unrelated-target control still returns `REF_TARGET`.

The broad scan is an Admission permissiveness check, not the disposition authority. `_predecessors:347–368` selects the evaluated exact target or its historical cutoff, and `_resolution_rows:596–608` independently requires the root to name that target or one of those exact predecessors. No call to `carries` grants disposition effect. A refused TASK_RESULT is absent from `State.submissions`; a REJECTed request's admitted/salvaged result can be present. Ended/abandoned admitted submissions remain searchable, but their renames are not imported into another evaluated state's predecessor set.

The signed human control demonstrates this distinction without relying on an always-ineligible actor: the same recognized owner answer at the submitted-only target is admitted but **ineffective with `WRONG_TARGET`** in the head query, becomes **effective with no reasons** in its matching real rename frame, and leaves the old target's BLOCKER unchanged. Static inspection supports the analogous non-widening claim for unrelated ended frames. Separate signed abandonment, latched-end and restored-tenure campaigns were not run; the restoration discriminator is explicitly synthetic.

**B2 — closed for this recheck.** `engine.py:1295–1300` retains the shape error returned by the declared readable grammar, rather than changing the discriminator and recomputing identity. The helper in `ledger/evolution.py` and its imports are removed. A schema-1 TASK_RESULT containing the schema-2 typed slot now produces both `SCHEMA_RECORD` and `SCHEMA_UNSUPPORTED` through signed Admission. Version-only, shape-only, both and unknown-version controls pass. A real listed-REISSUE control passes, preserving its exception. Detailing §12.3 now names the declared grammar and the §6/§10-L10 routes disclose the historical suppression.

**B3 — closed for this text recheck.** Challenge revision 3 uses the eligible witnesses' union. Its A recommendation is explicitly a direction to design, with frame/retry/rebase/abandonment/integration obligations still owed; its non-recursion statement is confined to the demonstrated coverage-trigger self-call. B records the human statement's self-exemption problem. C retains the dependency/bounded-repeat work. D is an explicit product restriction requiring stakeholder decision. The revision-1/current letter mapping is supplied. None of these proposals is thereby accepted or proven implementable.

## Cost and compatibility notes

The search is finite and short-circuits, but its cost is broader than the new white-box test shows. On a negative lookup, `carries` may inspect **all F submitted frames**. `frame_at`/`frame_state` memoize geometry within a History; they do not make the initial construction of each unrelated frame free. Each new `SimpleNamespace(s=s)` also loses the workflow lineage cache, so the admitted declarations can be rescanned per frame and per resolution. With H prefix positions and U declarations per position, that part can cost O(R·(F+1)·H·U) for R negative resolutions, plus frame construction and directed-name closure costs. This is an algorithmic bound, not measured production latency.

The synthetic count probe controls frame construction below the owner and measures only historical-view reads: `(H,F,R)=(4,3,1) → 16`, `(8,6,1) → 56`, `(8,6,2) → 112`. No scale threshold was invented. Share the prefix lineage index or narrow the applicable search if this cost matters; B4 already requires reconsidering this boundary. No production-scale timing or resource qualification is claimed.

The repair diff changes no protocol source, dist, Core snapshot, schema grammar or ACCEPT stop. The schema-1 Admission branch remains unchanged. The focused listed-REISSUE and directed historical/no-backward-carry controls pass. Cache identity remains `/27`; this review does not certify cross-build checkpoint/core reuse or frozen-system byte parity. Old review receipts remain bound to their actual candidate, and pending cores still owe their real reconstruction/showing checks.

## Executed evidence and reproducibility

All candidate executions used the requested interpreter, from `/tmp/codex-2br2/orchestrator`, with `PYTHONPATH=src`, one test/probe process at a time. External scripts add the clone's current directory to `sys.path` solely to import its fixture package. No candidate file was patched.

| Execution | Result / retained evidence |
|---|---|
| `-m unittest -v tests.ssds.test_gate_slice2b_readings` | **8/8 pass**, 71.876 s; `/tmp/codex-2br2-focused.log` |
| Two adapted prepared discriminators | **2/2 pass**; `/tmp/codex-2br2-discriminators.py`, `.log` |
| Focused signed regression listed below | **5/5 pass**, 33.508 s; `/tmp/codex-2br2-regression.log` |
| Final signed readable rename/result/human/locality control | **1/1 pass**, 7.994 s; `/tmp/codex-2br2-signed-final.log` |
| Same signed trajectory plus unavailable-tree fault | **1 error**, 8.623 s, B4; `/tmp/codex-2br2-signed-unavailable.log` |
| Synthetic cost count | Assertions pass; three counts above; `/tmp/codex-2br2-cost.py`, `.log` |
| Both candidate deltas, `git diff --check`; clone/main tracked state | Clean |

The five regression selections were `test_gate_source_schema2.Results.test_a01_in_flight_and_a02_unanswered_vs_typed_conformance`, `test_gate_source_schema2.Reissue.test_a01_reissue_preserves_schema_inside_new_entry_and_adverse_effect`, `test_gate_source_schema2.References`, `test_gate_source_projection.DirectedRename`, and `test_gate_source_projection.Projection.test_a04_directed_predecessor_carry_never_later_revision_backwards`, all under `tests.ssds`.

**Adaptations and unsuccessful attempts retained:** the original prepared discriminator imported the now-removed helper and omitted newly-read synthetic record targets/state members. The adapted diagnostic asserts the real declared-wire violation plus version code, with the signed test deciding engine behavior; the lineage discriminator adds ordinary result/answer targets and an empty submissions map while preserving its restored-target construction. Its first launch failed to import `tests` from the external script location; adding the clone directory fixed only that harness issue. The first signed typed result omitted the candidate frame and correctly failed target existence (`/tmp/codex-2br2-signed.log`); the declared-frame version passed (`/tmp/codex-2br2-signed-frame.log`). Extended human/fault controls then reached the injected KeyError (`/tmp/codex-2br2-signed-human-unavailable.log`). The final script separates the passing normal trajectory from the real-reader-exception fault. These were test-input/harness changes, not candidate fixes or hidden passes.

Reproduce the deciding controls with:

```bash
cd /tmp/codex-2br2/orchestrator
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/codex-2br2-discriminators.py
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/codex-2br2-signed.py SignedCarry.test_prospective_and_unrelated_frame
PYTHONPATH=src /tmp/claude-1000/ssds-runtime-20261115/bin/python -B /tmp/codex-2br2-signed.py --unavailable SignedCarry.test_prospective_and_unrelated_frame
```

Probe SHA-256 identities: discriminators `c1717d04bce2148d5a36fe1a330ca896e72feec3128a81e79af11374b043e183`; signed script `60f341fe9c6a59e216d08f8e7edea2bfe8188a589d6aca2b1a5b09e5d9f269a5`; cost script `8dd4bac3307cdce2cb976be4bdeb9b71d69805432d72950bddbfefc42268d135`. Deciding fault log: `e20746bc92fad4494101313e92f5980f3cbb4c37fd0db8a6fd8879e803f36bb7`.

**Not run or certified:** full suite, complete §12/§8 acceptance matrices, every signed replacement/restore/abandon/rebase lifecycle, eligible/ineligible REVALIDATE-origin matrix, complete bounds/secrets combinations, frozen-system parity, cross-build cache reuse, positive Q/U gate acceptance, production consumers, real ledger/install/exposure, scale/concurrency/recovery, L9h or scientific D1/D2 validity. The handoff's external `full-97c1a041/suite.txt` had 17 `OK` module lines at the last sample and no final aggregate; it is partial author evidence, not a completed suite result. I neither restarted it nor ran a substitute full suite. Required unexecuted acceptance remains owed; the bounded text PASS does not discharge it.

## Three required answers

1. **Material findings:** B4 is the new executable blocker. Original B1's readable compatibility defect, B2 and B3 are repaired within the stated coverage; the existing SC-7B0S2-W1 remains unresolved. Cost and coverage limits are above. No material scientific-result finding was identified. No agents were launched; all material tool-derived findings, including failed/invalid probe attempts, are reported here.
2. **Realized results / gate evidence and null envelope:** yes, this work executed technical fixture results and prepares bounded review/gate evidence. Examined: the exact repair deltas and relevant assembled Admission, frame, lineage, source/disposition, wire-diagnostic and REISSUE owners; detailing §12 and challenge revision 3; both prepared discriminators; the selected new/regression tests; readable signed target-local behavior and one unavailable-tree fault. Materiality basis: ability to change legitimate reference admission, disposition permission, controlled failure, diagnostics, resource dependence or the stakeholder's option choice. The materially unexamined areas are listed immediately above. No empirical scientific campaign, pipeline result or scientific interpretation was evaluated; no accepted scientific D1/D2 authority is relied on for a scientific judgment. No product retention/projection behavior was changed. This report/scripts/logs retain AI assertions and fixture observations, not stakeholder acceptance or product authority.
3. **Variants, selection and lineage:** yes. Static code comparison covered **two states** (`0ebdd59d → 97c1a041`); runtime execution used only the unchanged final build. Text comparison covered **two states** (`2b5900fc → 7ac938d6`), including **four conceptual options A–D**, without implementing or selecting one. The signed probe had **four successive harness/input revisions**: omitted-frame negative; corrected declared frame; added human and KeyError fault controls; separated readable/fault modes using GitReadError. The final revision ran in both modes. The prepared helper script was adapted and then had an import-path correction; the cost probe exercised three synthetic input sizes. Selection criterion was discrimination of the bound contract and the new availability risk, never maximizing green tests. The fault probe is exploratory follow-up after inspecting the broad scan; it is not independent confirmatory evidence for a pre-specified campaign. Author fixtures and prior discriminators were reused and are not held-out data; there was no dataset split or held-out evaluation. Build lineage supplied by these records is `1ee2d877 → 5197b188 → 0ebdd59d → 97c1a041`; text lineage is `5197b188 → 2b5900fc → 7ac938d6`. Earlier author/reviewer search counts and selection history remain unknown beyond the supplied records; these are local counts and a lower bound on the broader history. No delegated work was double-counted.

Asserter: Codex, GPT-family AI reviewer. B4 is an observed injected-failure finding at the bound build; revisit after its owner-preserving repair and the deciding signed positive/negative controls. This report grants no integration, stakeholder ratification, G2 or production acceptance.
