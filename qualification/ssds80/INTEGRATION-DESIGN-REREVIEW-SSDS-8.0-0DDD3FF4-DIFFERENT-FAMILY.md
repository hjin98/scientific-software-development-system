Governing SSDP version: 7.2.1.

# Independent integration-design re-review at 0ddd3ff4

## Serious Challenges

**No new SERIOUS CHALLENGE confirmed.** W1 is an incorrect assertion in the proposed design, not an established defect of accepted architecture. The first Review's conditional I3/C20 conclusion and separate S-14/A12 authority boundary remain unchanged; this delta supplies no reason to reopen them.

**Overall verdict: NO-PASS. V1, V2 and V3 are closed at the design level. W1 remains:** D7 incorrectly calls repeated submission of one colliding identity a mandatory strand, and overstates what requiring `C != B` guarantees. Correct that decision premise before accepting the design. This verdict does not assert that the repaired integration mechanism has a demonstrated remaining identity collision.

C18-C24 remain stakeholder decisions. This Review accepts no design, amendment, product scope or implementation and authorizes no build, publication or adoption.

Reviewer: OpenAI Codex, GPT-6 family; exact served model identifier unavailable. Fresh review context, no author/checker conversation beyond supplied artifacts, no sub-reviewers. Different-family status is relative to the handoff's author/checker series, not the earlier GPT-6/Codex Review. Repository text attributes that series to a same-family checker and names Claude probe paths; exact served identities and isolation were not independently authenticated. Shared sources, conceptual framing and toolchain remain common-mode limits.

## Blocker

### W1 — D7 mistakes a repeated colliding answer for an obligation with no admissible answer

**Owner:** proposed D3 design §10/D7, its RR-2 detailing route and §11's revision-6 disposition. **Candidate locations:** lines 1246-1259, especially 1251-1258; repeated at lines 1398-1407. All candidate line numbers refer to the blob at `0ddd3ff4`.

**Concrete counterexample to the stated strand:**

1. At head `B`, `o1` submits `(B,B,∅)`. A different item's `o2` submits the same tuple. The built `REF_PRODUCING_CONTEXT` check refuses `o2`'s result, as D7 now correctly states. That refused result is not an admitted iteration.
2. Integrating `o1` leaves the head at `B`. D7 then says `o2`'s re-dispatch “can only submit `(B,B,∅)` again” and concludes every correct answer is refused until an unrelated head move.
3. But `o2` can create a distinct immutable candidate commit `C2 != B` with `tree(C2)=tree(B)` at that same head and submit `(B,C2,∅)`. Catalogue §7.1 does not require candidate identity to equal base identity when their trees agree; §10.4 permits empty drift. I5 itself explicitly permits exactly this case at lines 408-414.
4. Its transformation identity differs from `id(B,B,∅)`, so the first item's producing context creates no refusal for it. There is no merge-branch copy collision either: this candidate is an ordinary one-parent same-tree commit. I5's empty branch still gives `C_n=B` and `integrates=id(B,C2,∅)`. Fresh task evidence/review can therefore proceed without any unrelated head move or new candidate-inequality rule.

The colliding answer and a repeated-refusal/no-budget loop are real possibilities. The stronger §10.3 defect—an obligation whose **every** correct answer Admission must refuse—does not follow. This distinction is material because D7 uses that alleged impossibility to justify a new restriction at detailing.

The proposed route is also overstated: requiring only `C != B` does not ensure that each task has its own commit. Two tasks may both submit the same non-base same-tree commit `C1`, and the producing-context collision remains. Conversely, constructing fresh task-distinguished commits is a sound escape, but it is stronger than the inequality and already available in the stated example.

**Real owners checked:** catalogue §7.1, §10.3-§10.4 and register RR-2; `ledger/schema.py:594-620` (`transformation_id`, `submits`); `admission/checks.py:377-387` (`producing_context`); `admission/engine.py:700-704,778-783`; `derivation/items.py:247-263`. RR-2 genuinely leaves producing-context reuse open; this finding neither closes RR-2 nor removes the built protection.

**Fresh evidence:** `review_probes.py` in the permitted probe directory constructs real same-tree Git commits in a scratch product-object repository and executes the unchanged production identity, submission, merge and producing-context functions. It demonstrates the original collision, the same-head escape, and the failure of `C != B` alone to imply task uniqueness. The producing-context function is extracted unchanged from its AST to avoid unrelated eager imports. This is a discriminator for D7's universal claim, not an execution of Admission or a qualified ledger.

**Minimum repair:** describe the observed identity collision/retry hazard accurately, or identify a separately applicable rule that actually excludes the same-head escape. If recommending fresh per-task candidate commits, state their construction/uniqueness condition and whether it is a producer convention or an Admission obligation. Do not present `C != B` alone as guaranteeing uniqueness or as necessary to cure an established universal-refusal strand. Reconcile §11's revision-6 assertion with the corrected §10. No source or mechanism edit is requested by this Review.

## V1-V3 closure

### V1 — Closed: branch identity and inverse recovery

**Locations:** I5 lines 411-420, 467-514; I6 lines 594-599; I7 lines 657-669; I8 lines 710-735; §5 lines 927-931; detailing discriminators at lines 1123-1128.

- **Empty, moved or unmoved head:** `Y=X`, `C_n=B_n`, `integrates=id(X)`. Two distinct same-tree originals therefore remain distinct, including `C != B` at an unmoved head. No `(H,H,A)` rebase is invented. Empty executions on the actual merged head retain frame `X`, whose frame tree is that head's tree.
- **Nonempty, unmoved:** `Y=X`, `C_n=C`, again direct identity.
- **Nonempty, moved:** `Y=(B',C',A)`. The deterministic spec includes the original `id(X)` in its message as well as `[B',C]` in its parents. Distinct originals, including a shared `C` with different adoption sets, have different specs/commit identities under the usual content-addressing assumptions.
- **Direct versus inverse collision:** a submitted tuple that is another submitted transformation's merge-branch rebase is refused by `REF_REBASE_IDENTITY`. Both submission orders and all previously submitted statuses are covered. The original and the copied candidate cannot both enter the admitted submission set. Readback uses submissions admitted before the integration entry, not derived pending membership. Identical submissions of one tuple remain one transformation/enactment identity; this is distinct from RR-2's cross-context reuse issue.
- **Filter:** with raw parents `[B2,C]`, only originals with candidate `C` can produce the copied spec. Any other readable parent list excludes equality. Unreadable parents cause exhaustive comparison, not a negative answer. The reverse-order check examines every earlier submitted candidate; the stated cost is a parent read per prior candidate plus spec work for matches or fallback. The separate injected product-repository parent reader is realizable beside `trees`; Derivation does not call Git itself. Disabling replacements is necessary for this filter, as D8's probe confirms.
- **Refusal route:** a refused machinery-copy result does not end the obligation. Reminting the same desired tree under an ordinary task-distinguished commit breaks the copy identity and preserves a valid retry. The probe exercises such a retry. No compulsory strand from this guard survived the bounded review.

I8 preserves enactment identity for acting records and permanent integration; I7 chooses the actual execution commit; the trial is explicitly changed to use `C_n`. These are coherent design obligations, with assembled acting/trial/discharge tests explicitly owed at detailing. They have not been implemented or runtime-qualified here.

Fresh probe: 14 bounded assertions for the I5 model, covering the two empty originals at two heads, unmoved/nonempty, copy admission in both orders with the other's status varied, merge readback, shared candidate/different `A`, and a copy-refusal escape. The I5 spec/guard/readback are reviewer models of unbuilt design, using production merge/identity leaves; their success is not independent execution of future Admission or Derivation consumers. The filter's completeness is the parent-list argument above; no production parent reader yet exists to qualify.

### V2 — Closed: F43 and C24 now expose the actual tradeoff

**Locations:** I9 lines 778-799, 825-826; §5 lines 936, 946, 948; C24 lines 1082-1098; §10 lines 1237-1238.

F43 and Phase F row 10a explicitly defer searching deeper equivalent publications. I9 now carries that limit for both §22.2's third row and `late(n)`. The second row and step-9 equality-at-`obs` test are correctly distinguished.

Fresh production-class discriminator: distinct `C` and `Q` descend from `B` with equal trees; `R` descends from `Q`, adds unrelated content, and does not reach `C`. First observation `R` is `PUBLISHED` under the full rule, but real `Publication` returns `OVERTAKEN`; a later observation of `C` produces `late=(1,)`. Thus a false critical late-publication attention is a real consequence of retaining F43.

The revision correctly avoids attributing new runs or re-application to the classifier alone. Re-evaluation follows the absorbed tree regardless of publication label. When that tree preserves the integrated outputs and the predicate holds, duplicate discharge prevents re-application; when it actually changes those outputs, absorption causes the resulting drift/run effects independently of the misclassification. This matches catalogue §22.2's explicit exception.

C24 fairly offers retaining the disclosed approximation through scratch-only G2 versus adding an ancestry-path reader and per-classification walk at L7. It identifies the latter's correctness merit, additional reader/wiring/work, and the requirement to reopen the approximation before governed publication. This is a proposed stakeholder choice, not authority already granted by F43 or this Review. See the wording note below on “costs nothing.”

### V3 — Closed: C19(d)'s budget statement is accurate

**Locations:** lines 1005-1017. Catalogue §10.3 counts admitted `TASK_RESULT` records; F37 keeps refused records out of S0; real `ItemObligation.iterations` counts its admitted enactments. Repeated missing-frame refusals cannot, by themselves, exhaust that budget. C19(d) now says so, distinguishes an admitted `BLOCKED` result/report or a candidate avoiding the frozen structure, and fairly states the discarded-work cost and the alternative's merit of avoiding a pending candidate across adjudication. A dispatch wait would need its own rule. No changed counting rule is smuggled in.

## D8, stale text and non-blocking notes

- **D8 is accurate.** Current `content.git._environment` omits `GIT_NO_REPLACE_OBJECTS`; real `read_tree` therefore follows a local commit replacement. A scratch replacement also falsifies the commit parent list that would filter I5's inverse. The probe demonstrates both changes and shows that injecting `GIT_NO_REPLACE_OBJECTS=1` into the unchanged reader's environment restores the original tree. Specifying the new parent reader and `read_tree` to disable replacements is sound for these reads. Wiring and enforcement remain future implementation checks; this Review does not claim all other Git readers have been qualified against replacement behavior.
- **Stale status, non-blocking:** line 18 still says “revision 3” while line 7 and the nearby history identify revision 6. Correct the summary label when reconciling the design; this does not alter the repaired mechanisms. §11's dated “not re-checked” statements are chronology, not fresh evidence. W1 separately requires correcting its current revision-6 strand assertion.
- **C24's “costs nothing in G2” (line 1092):** read narrowly as no governed-ref publication exposure. It still misclassifies reachable scratch cases and can consume fixture/debugging or human-attention effort. I9/C24 disclose the actual semantic cost, so this is a wording note, not another blocker.
- **D1-D6 remain carried.** The bounded delta does not discharge their detailing obligations. In particular the original-admission attribution and decision route for late fence effects, write-scope agreement, SHA-1 precondition and real writer checks still need their named owners. C18(b)'s reduced identity/recovery machinery is now stated fairly.
- **Out-of-matrix pass:** separately reconstructed task-specific enactment, permanent integration, S0 recovery and no-stranded-obligation invariants from accepted owners. Tried empty/retained-content identity, reversed and historical copy submission, refusal retry and publication misclassification trajectories. No additional accepted-authority inadequacy or mechanism-level blocker survived this bounded pass. W1 rejects the proposed residual's universal quantifier rather than manufacturing an upstream Challenge.

## Immutable binding and applicability

Review date: 2026-11-06. Branch: `ssds-8.0-graph-native-architecture`.

| Input | Git identity |
|---|---|
| Candidate commit | `0ddd3ff49cd73d266dddb72790aae9e4730ae964` |
| Candidate design blob | `1c10eca25f44d1a697da1a14756f9145f4fc55e2` |
| Baseline commit | `2ec774090c9789e8691d55c2afe4976f2530e957` |
| Baseline design blob | `2c4fb21d32118895a2a0091bf85dfd9b3243b814` |
| Inspected HEAD | `712fe3fa9ccaddc141202668a7ff70d6042bc5d8` |
| Current handoff blob | `ccdd0cf8af8b32afdfa9477d9c7ba4ab4d0ccfc2` |
| Accepted Manual A1-A11 blob | `38f75696a94a3eb8565fccb3f09f2eba6bbc09c9` |
| Catalogue blob | `90bf3eae031966bc7f2324082428ef33c381fd46` |
| Phase F plan blob | `b5e2b2b57c3ae65df324ccbdc896d4d051c0b22b` |
| Stakeholder record blob | `402b22b04253d822d66dd7bfe2e8c9e5e1ddae98` |
| Gate-lift plan at candidate | `2659d0c7cbf0f4a937206835324a38987e09639d` |

The candidate-to-HEAD changes are the handoff, gate-lift plan and design freeze/status line. Named production owners, fitness file, Manual, catalogue, Phase F plan and stakeholder record are unchanged across that range. Review findings use the pinned candidate, not the later freeze line.

`PROTOCOL-RELEASE-STATE.yaml` identifies SSDP 7.2.1, public/semantic source `aaeaf8b6b2121b9fb8aba31917c8265649c43954`, recovery `efdd1b59a7592b1cecef0a0013c35b54a7a6315d`. The entered repository D3 skill, abstraction, architecture, workflow, definition, testing and evidence references match that accepted source. The installed software-design skill and local SSDS falsification-review checklist were also consulted. Historical assistant memory supplied routing/checklist orientation only; no historical PASS or factual finding was treated as current evidence. Project PEM stayed cold: this bounded review re-derives a proposed extension and its local residual from exact owners, without replacing mature machinery, using a learned capability or reviewing PEM behavior. No project-memory absence claim is made.

## Executed evidence, coverage and mutation boundary

Probe: `/tmp/ssds80-integration-design-0ddd3ff4/review_probes.py`.

- Python 3.11.15; `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=orchestrator/src`.
- Command: `/home/samjin/.local/share/uv/python/cpython-3.11-linux-x86_64-gnu/bin/python /tmp/ssds80-integration-design-0ddd3ff4/review_probes.py` with the above environment.
- SHA-256: `d1d37bafd30a4ccc5efe7f7f4120b78bc64d6f0a1725ce7d81996306fa15079b`.
- All assertions passed. One reviewer-authored probe script, first execution successful; no failed variant was omitted or selected away. Cases were chosen by this reviewer from the handoff's discriminators and W1's counterexample. Earlier author/checker experiments were not rerun or counted as fresh independent evidence, and their total search history is not claimed known.
- Production leaves run unchanged: tree representation, merge, canonical JSON, transformation identity/submission, producing context, Git tree/ancestry readers and publication classifier. Facade imports are bypassed through isolated module loading; the tiny canonical-JSON export shim points to the real function. The unbuilt I5 spec/guard/inverse is explicitly a reviewer model. No ledger, SSDS home, Admission instance, runner or publisher is created or accessed.

**Not checked:** exhaustive lifecycle or direct/chained equivalence enumeration; arbitrary-mode pure Git encoder parity; full Admission authorization/currency/legality; production parent-reader wiring; historical cache/replay, acting records, trial equality and discharge through assembled consumers; runner custody or assessment execution; runtime publication/quorum/crash/fence/ABA behavior; full regression, packages, distributions, frozen-resource or snapshot acceptance; A12 re-review; independent authentication of checker identities. Those are not asserted complete. Required future detailing checks remain future obligations, not green evidence at this design gate. No scientific data analysis or realized scientific result was produced or reviewed; the delivered gate evidence is limited to software-design semantics and these deterministic discriminators. No material scientific finding was identified in that scope, and no numerical/scientific adequacy claim is made.

The named record was written within the first few steps and refined in place. Repository writes are limited to this record; scratch object/probe writes are confined to the authorized `/tmp` directory. No network, commit, push, checkout, credential reads, `~/.ssh` or `~/.ssds` reads, SSDS-home access or ledger operation was performed. Pre-existing unrelated untracked entries remain untouched. Final readback and whitespace/mutation-boundary verification are recorded below.

Final verification: complete record read back; `git diff --check` and the record-only `git diff --no-index --check /dev/null <record>` passed. Tracked worktree diff is empty; HEAD remains `712fe3fa9ccaddc141202668a7ff70d6042bc5d8`. Status shows only this new record in addition to the original unrelated untracked entries. Probe hash rechecked unchanged.
