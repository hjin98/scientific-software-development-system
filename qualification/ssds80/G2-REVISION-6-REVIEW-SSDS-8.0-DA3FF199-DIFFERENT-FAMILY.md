Governing SSDP version: 7.2.1.

# Bounded independent different-family Review — G2 revision 6

**Overall verdict: PASS, for the bounded delta `1da5381a..da3ff199` only.** No blocking finding or new SERIOUS CHALLENGE survives this Review. The proposed rows faithfully concretize the accepted A11 text; the changed foreign and route predicates agree with the applicable Manual rules. Four surviving mutations expose limits of the supplied cases, detailed below; independent supplementary probes distinguish all four and the candidate passes them.

This is technical Review evidence, not stakeholder acceptance of revision 6, production qualification, completion of A10/A11's real-owner discriminators, or additional implementation/real-ledger authority. Existing shadow authorization and unresolved challenges retain their own scope.

## Reviewer, engagement and independence

OpenAI GPT-family Codex, reviewing on 2026-11-05, directly engaged by the SSDS 8 stakeholder. The engagement states that the authors are a different model family and that the stakeholder requested Codex reviews when needed and autonomous continuation. I did not author this candidate. Author-family provenance is the stakeholder's representation, not independently authenticated metadata. No additional agent or model was launched.

I reconstructed the relevant rules from the Manual, accepted proposal and stakeholder decisions. The same-family check's conclusions were hypotheses, not an oracle. A lightweight prior-review memory lookup supplied procedural cautions only; no earlier verdict was carried forward. Shared training/corpus, author framing, the repository, diagnostic abstractions, Git and Python remain common-mode limits. Family separation does not establish epistemic independence.

## Binding and mutation boundary

| Object | Exact binding |
|---|---|
| Branch / observed HEAD | `ssds-8.0-graph-native-architecture` / `638c217ccb175919d3055ccecbe2f3369504b687` |
| Candidate | `da3ff1997e85defa49f6d4a424b733094a077467` |
| Baseline, accepted A11 application | `1da5381a7aecf04f2b7ae0fe311557a977711828` |
| Handoff | `qualification/ssds80/G2-REVISION-6-REVIEW-HANDOFF-SSDS-8.0-DA3FF199.md` at observed HEAD |
| Governing public source / recovery | `aaeaf8b6b2121b9fb8aba31917c8265649c43954` / `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`, independently read from root `PROTOCOL-RELEASE-STATE.yaml` |
| Applied Manual blob | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Accepted A11 proposal blob | `6c4935961bb4631a0c58d97e4743985da020d48b` |
| Candidate A11 file blob | `da406246eb71189538648902e042b019b749bf65`; compared with the accepted blob: lifecycle/header/review-record updates only, no change to §§4–9 |
| G2 workplan blob | `0a2236932a1a68c6f4bb8d5bd6b6dc57df35265e` |
| S-10 draft blob | `89e0978f3d5d775256b2a2da653f60fd6a3a14db` |
| `pem_gl.py` / `cases_gl_pem.py` blobs | `ab98e9c3547a5a97680d40d3491884fa6f7e3409` / `ec069e5bcb93476c18be61f70f97c9d8a3f3363d` |
| `a11_model.py` / `cases_a11_model.py` blobs | `0764d57eeb2c47ff311d02d2772f366e02020763` / `be5d7444a5b483fe392f1100718e7f054138b897` |

The substantive commits are `039f762f47933d4d544ae930f088a8aaf950d946` and the candidate. Commit `ad6851d7d699dca9b507a78efe7962a439c28a6f` records SD-139 and is excluded from candidate judgment as requested. HEAD adds only the handoff after the candidate. Reviewed working files match the candidate. The loaded source role/kernel/architecture/workflow/testing/definition references match the pinned public-source ref.

Only this repository file was written. All scripts, module copies, logs and mutation results are under `/tmp/ssds80-g2-rev6-da3ff199/`. Existing untracked files were preserved. No network, credentials, SSDS home or ledger was accessed; no commit or push was made.

## Serious Challenge and blockers

**SERIOUS CHALLENGE: none newly established within this delta.** The existing SC-G2 threshold decision remains with its separate Manual amendment under SD-125; this Review neither resolves it nor reopens its accepted routing. SC-U4 and unrelated phase findings were not re-reviewed.

**Blockers: none.** No `V1` or later blocker is assigned.

## Documentary falsification and disposition

Paths below are relative to the repository; line numbers bind the candidate. `G2` means `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`; `S10` means `qualification/ssds80/GATE-LIFT-STAGE-S-S10-DRAFT.md`.

| Surface | Comparison and decisive attempted trajectory | Disposition |
|---|---|---|
| S-4 offer record and classification, G2:238–239 | Compared with A11 §§4.2, 4.3, 4.11–4.12 and Manual §§3.5, 18.1–18.3. Agent-produced offers, unrelated human histories, unknown offer references and inapplicable dispositions retain their refusals. Human/Dispatcher provenance, candidate object custody, snapshot base and signing route, result-member rather than slot, identity minimum and the two intake steps are preserved. `RECONCILE` derives nothing, consistent with SD-114. | Faithful; no added authority. |
| S-4 carrying and review, G2:240 | Compared with A11 §4.11 and Manual §§5.10, 8.3 step 7, 16.5, 18.1–18.3. Attempt: an unnamed rejected offer gives path `p` blob `b`; another offer is absorbed but gives another path/blob, or gives `(p,b)` with an adverse disposition standing. Neither exempts `p`: the row requires that path/blob and an independent `ABSORB` with no adverse disposition. A named offer still requires its own permitting disposition even if no blob is shared. A late offer or lapsed absorption causes re-evaluation of acceptance **and independence**, so an agent's advance acceptance cannot bypass the human item. Refusal is a new iteration, not a new latch/reclassification mechanism. Same-obligation snapshots keep the collected actor among authors; other-obligation snapshots meet the required-item rule. | Prior B1 wording repair independently sustained. Trivial/common blobs remain subject to the accepted rule; measurement is deferred, not silently exempted. |
| S-5 reconstruction status, G2:241 | Compared with Manual §§19.3, 19.5 and A11 §4.11. Agent/unqualified records cannot raise status; the minimum is over applicable standing human records. A changed unit lacking its own allowed equivalence path, or a changed scope, cannot inherit status. Undirected traversal is confined to status, not silently substituted for directed content-basis traversal. A downgrade after the carrier base counts at integration. | Faithful. Cutover's existing policy minimum is preserved; SC-G2's separate reliance threshold is not chosen. |
| S-5 mode/domain movement, G2:242 | Compared with Manual §§7.5, 8.3 step 4, 19.1, 19.5–19.7 and A11 §§4.11–4.12. Attempt: move a legacy unit directly into native governance without release or through the admitted frame; move a native unit to ungoverned; change domain while relying on the new transition form. Release/frame/cutover/rollback conditions remain mandatory, and domain release remains fail-closed under SD-111. The route to Manual §19.5 supplies the subject-specific conditions 1–6; a part does not gain its own status or acceptance. | No contradiction or unrealizable added obligation found. |
| S-6 identity and consultation, G2:243 | Compared with Manual §§3.5, 19.9, 20.3 and A11 §4.11. Attempt: a fork re-adds a producer locator dropped before the fork; a repository moves at the qualified head; an undeclared git pin is consulted; the reported repository differs from the local pin. The row preserves historical fork disjointness, position-relative replacement, a recorded adverse no-triple answer, and admission's exact pin comparison. No-subject outcomes carry no repository. | Faithful, including the existing no-triple reasons. Identities remain ledger claims, not proof of actual governance. |
| Schema and authorization, G2:225–244 | Compared with A11 §§4.12, 5, 9 and SD-136–SD-138; gate-lift plan §§3, 4 L1/L3/L8, 6. Decision 9's in-place option was accepted, but confirmation at L1 remains. New fields retain the closed-object audit and fail-closed sequencing. Decision 10 and F1/GR13 remain separate stakeholder decisions. | No real-ledger permission or premature Stage D closure inferred. |
| S-10 items 1/3 and O-11/O-13, S10:65–74, 146–170, 440–451; G2:246–263 | The Manual §16.11(a) predicate is exact membership of the root's `repository` in the declared list at the evaluated state, never `project_id`/genesis-name equality. Any declared source spelling can name this project; every foreign root's owner route remains external. A11 §19.9 selects the list; the PEM functions consume it. Local root + undeclared source is external; local root + declared source without a located unit is unresolved. | Faithful; no surviving interim hypothetical mapping in these operative passages. |
| L2 consequence and counts | Compared with A11 §5 and A10 §7 #6–#8, #10, #19, #20, #22–#24. A fixture with an actual declared list can now exercise local bindings. This does not discharge #24: real reader, derivation, conformance, Admission and interface paths, index discard and replay remain owed. The real shadow's declaration and accepted fresh publication remain separately required. PEM 98/41 and A11 101/31 were recomputed. S10/G2 references and revision log agree. | Correct design/qualification separation. |

An out-of-matrix adequacy pass asked whether a locally conforming row could let repository presence create authority, omission of an offer buy weaker review, frame status evade a late downgrade, or an identity spelling turn foreign memory into accepted authority. No new counterexample against this delta survived. This is documentary reasoning over the specified scope, not execution of those production trajectories.

## Executed evidence and independent mutations

The prescribed `python3 -B -I run_models.py --seeds` ran from `qualification/ssds80/models/`, with `TMPDIR` restricted to the allowed scratch directory. The first run used the system Python 3.10.12 and exited 0, but does **not** satisfy the handoff's version requirement. I then reran with the installed `/home/samjin/.local/share/uv/python/cpython-3.11.15-linux-x86_64-gnu/bin/python3` (Python 3.11.15): **exit 0**, final `OK`, seeds `OK`, zero settled misses and zero unreproduced named refutations in both relevant modules. Logs: `run-models.log` and `run-models-py311.log` in scratch. Earlier-rule diagnostic misses are expected counterexamples, not candidate failures.

I wrote `mutate_review.py` in scratch, creating independent copies of the full candidate `pem_gl.py`, changing only `foreign` or `route_class`. Each mutant ran all 98 PEM settled expectations; exceptions counted as failures. No candidate expectation was edited. The script also recomputed 41 PEM and 31 A11 refutation entries (101 A11 cases).

| Mutant | Candidate PEM case outcome | Independent oracle mismatches |
|---|---|---:|
| F01 all roots foreign | Killed, 3 cases | 36 |
| F02 no root foreign | Killed, 3 cases | 118 |
| F03 case-fold root identity | Killed, 1 case | 18 |
| F04 normalize root `/` to `-` | Killed, 1 case | 18 |
| F05 substring root matching | Killed, 1 case | 3 |
| F06 compare `project_id` | Killed, 4 cases | 62 |
| F07 index missing `repository` instead of `.get` | Survives supplied cases | 180 |
| F08 use only first declared identity for root | Survives supplied cases | 15 |
| R01 ignore foreign-root guard | Killed, 1 case | 84 |
| R02 source must equal root spelling | Killed, 1 case | 12 |
| R03 case-fold source identity | Killed, 1 case | 14 |
| R04 normalize source `/` to `-` | Survives supplied cases | 14 |
| R05 substring source matching | Survives supplied cases | 34 |
| R06 always resolve a local route | Killed, 1 case | 14 |
| R07 invert location result | Killed, 2 cases | 28 |
| R08 all routes external | Killed, 2 cases | 28 |
| R09 use only first declared source | Killed, 1 case | 12 |

The independent finite oracle follows Manual §§16.11(a), 19.9 and S-10 item 3: `foreign = not exact-root-membership`; route external unless both root and source qualify, then resolved/unresolved according to the explicit location input. It evaluated 7 root forms × 6 lists × (1 foreign check + 7 sources × 2 location states) = **630 evaluations**. The candidate has **zero mismatches**; all 17 mutants disagree. Some inputs deliberately test missing-field/invalid-source robustness; this does not qualify the PEM parser or route grammar.

A further **15 composed history checks** fed `a11_model.declared` into the actual candidate PEM predicate across genesis, before/at a replacement at position 7, and a fork at position 10: all passed, including the list checks. This tests the model composition only. Full scratch results are in `mutation-results.json`; the single script fixes the tested variants and oracle. No mutant was selected as a repaired candidate, and no candidate changes followed observed results. Historical author search/variant counts beyond the disclosed handoff are unknown; this Review reports its own 17 mutants, baseline oracle and history bridge, not a total development search count.

`git diff --check 1da5381a da3ff199` passed. Candidate-to-working-file equality and the handoff-only HEAD difference were checked. These are structural evidence, not semantic qualification.

## Non-blocking notes and retained obligations

1. **Supplied-case coverage, owner: `qualification/ssds80/models/cases_gl_pem.py:115–165`.** Four non-equivalent mutants survive. Concrete missing discriminators are a root lacking `repository`; a root matching the second declared spelling; and, with a local root, undeclared hyphenated or substring source spellings. For example, root `owner/repo`, list `[owner/repo]`, source `owner-repo` must be external; root `https://host/owner/repo` in `[owner/repo, https://host/owner/repo]` must be local. Add these to the maintained cases when that evidence is next edited. They do not refute the current functions: the independent probes establish their correct behavior. No blanket mutation-completeness claim is warranted.
2. **Historical model text, owner: `qualification/ssds80/models/external_gl.py:5`, `offer_mode_gl.py:6`, `cases_gl_offer_mode.py:65`; gate-lift plan §7 Q-L4.** The wider consistency search found unchanged Q-L4/design-input wording outside revision logs, including old S-6 behavior that submits nothing for an undeclared repository. Those are older design inputs, superseded for the current S-4–S-6 decision by A11 and the new rows; their green tests do not corroborate the replacement behavior. Relabeling them as historical would improve navigation. Operative S10 items 1/3, O-11/O-13, PEM functions and G2 S-10 block use A11; the current Q-L4 mentions there describe its settlement or explicitly retire the old reading.
3. **Acceptance follow-up, owner: gate-lift plan L8 / G2 revision log:580.** L8 still literally says revision 5's rows. The candidate explicitly records the follow-up to include revision 6's S-4–S-6 rows at acceptance. Carry that update into the accepted plan before implementation relies on it. This Review does not perform that acceptance or edit.
4. **Deferred qualification remains material.** A11 §8 discriminators 1–16 and A10 §7 #24 remain obligations at the production semantic owners. No helper/model result closes them. A11 decision 10, L1 confirmation, SD-111's restriction, SC-G2's separate amendment and measurement of common-blob/snapshot costs remain with their stated owners. The new rows do not introduce an unmarked product inspectability surface beyond the accepted Manual.

## What was not checked

No production implementation or `orchestrator/src` change was reviewed or executed. I did not inspect an actual shadow/external ledger, read an SSDS home, verify genesis/trust keys or signatures, import memory, append an identity, perform cutover/rollback, or measure operational cost. Real-root/genesis values were treated as bound documentary fixtures, not freshly observed ledger facts. `locates` is an input to the model: real Git object/section resolution, closed-schema parsing, persistence, replay and end-to-end Admission/Dispatcher behavior remain unqualified.

This is not a full G2, Phase G, A10 or A11 re-review. Unchanged S-10 choices (including O-1–O-5, the acceptance key and recurrence mechanisms) and older findings were not independently requalified. No live PEM lineage reconciliation or accepted-base/overlay validation was performed; the review concerns the proposed rules for reading memory, not the project's current memory publication. No realized scientific result or empirical software-outcome improvement was produced; the realized evidence here is the bounded deterministic diagnostic and mutation record. No new scientific finding or upstream D1/D2 tension was established in that envelope.
