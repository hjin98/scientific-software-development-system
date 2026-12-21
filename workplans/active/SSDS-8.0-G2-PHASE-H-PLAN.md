---
kind: ssds-shadow-phase-plan
workplan_id: SSDS-8.0-G2-PHASE-H-PLAN
protocol_version: 7.2.1
target_system_version: 8.0.0
status: draft (revision 1, drafted under SD-366 and SD-367, record item 188; not checked, not accepted; nothing built)
created_date: 2026-12-21
governing_workplan: workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md (revision 21; Stage D, §5.1 rules, §5.2 Phase H row, §5.3 group 8, §5.5 exit to G3)
governing_architecture: orchestrator/docs/ssds-8.0-architecture.md (accepted at G1, SD-50, with its accepted amendments)
g2_authorization: SD-55 (shadow implementation only)
previous_phase: workplans/active/SSDS-8.0-G2-PHASE-G-PLAN.md (exit accepted with the gate-lift's L10 exit, SD-362 to SD-364, record item 187)
phase_h_handoff: SD-75 (F47's ref restore and §5.7's recovery under INTEGRITY_HALT); SD-76 (§24.2's replacement lineage and its privacy harnesses); SD-59 (the out-of-boundary threat classes)
active_serious_challenge: none raised by this plan. Inherited challenges stay at their owners (SD-365) - SC-F1, SC-F-REBASE-REVIEW-1, SC-L9T1-1, SC-U4, SC-COVER-1 and SC-RR-CONTAIN (closure provisional), SC-G2 (resolved for activated schema-2 /4 only).
---

Governing SSDP version: 7.2.1.

# SSDS 8.0 — Stage D Phase H plan: adversarial and fault qualification

```text
STATUS: DRAFT, revision 1 (2026-12-21). Proposed, not checked, not accepted. Nothing is built.
        Drafted under SD-366 (record item 188); one GPT-family check and at most one re-check under SD-367.
        Five questions for the stakeholder (§7, Q-H1 to Q-H5). Q-H2 decides whether step H3 exists.
        One survey finding, F-H-1 (§10 S-6): the ledger's own Git runner honours the user's global Git
        configuration and hooks; SD-59 puts that class in Phase H, and H6 owns the repair.
START:  Phase G's exit and the gate-lift's L10 exit were accepted (SD-362, SD-363). Under G2 workplan §5.2,
        phases run in order and each starts after the previous phase's Review, so Phase H may now be planned.
        Nothing in it starts before the stakeholder accepts this plan and authorizes the step.
NEXT:   fresh same-family check of this revision; repair; GPT-family check (SD-367); then the stakeholder's
        answers to Q-H1 to Q-H5 and acceptance of the plan. Building any step needs its own authorization.
```

## 1. Scope and authority

The G2 workplan's Phase H row (§5.2) builds, shadow only:
- **adversarial, privacy and fault harnesses** over the whole shadow system (Manual §24-§26 under attack and fault; catalogue group 8);
- **F47's ref restore** in the Ledger Store, with its named extension of fitness B1's Git-writing rule, and **§5.7's recovery under `INTEGRITY_HALT`** (Phase F reading F50). Both are built before the fault harnesses exercise them (SD-75);
- **§24.2's replacement lineage** with its privacy harnesses: the re-encoding with sensitive fields replaced, the commit identity mapping, the private pseudonym mapping, and `LINEAGE_MIGRATION`'s qualification that the replacement derives the same state up to renaming (SD-76).

It realizes register rows §24-§26 under attack and fault, and the parts of §22-§23 that Phase F left to Phase H: failure points beyond group 4's named ones, the restore, the recovery route and §23.8's rows that need them. Its exit evidence is **acceptance group 8** and **the G3 package** of G2 workplan §5.5.

This file decides only D4 placement and order. Every behaviour cites the register row it realizes. A behaviour no row covers returns to Stage S (G2 workplan §5.6). G2 workplan §5.1 applies unchanged:
- expected values come from the register row and the Manual decision behind it (rows §24, §25 and §26 are accepted by inspection, so their expected values are the Manual's text). They never come from running `qualification/ssds80/models/`, and production code never imports those models (item 3). The catalogue's §31.4-§31.8 lists name cases; they supply no expected values;
- real owners execute every case (item 4). Fixtures alone qualify only mechanical properties (DS-001). Persistence and recovery claims use deterministic failpoints with the production owner executing (Manual §31.1);
- Core's own suite and the frozen-profile tests pass unchanged (items 1 and 6);
- no live agent run without an authorized campaign (item 7). Every agent-role record in Phase H is a fixture record signed with a fixture key.

**The SD-59 threat classes.** SD-59 bounded Phase D to misconfiguration and accidental aliasing and named, for Phase H's security and fault qualification:
- an actor with write access to the SSDS home or the operator's account;
- concurrent replacement of paths between a check and a write;
- mount and bind aliases;
- hostile global Git configuration, templates or hooks;
- filesystems that defeat the atomic-publish and durability primitives;
- a coherently rewritten private cache (Review 0e49deb N1).

The Phase D Review of `b341109` added two classes: crash and concurrent-reader high-water monotonicity, and resource and scaling qualification. That Review also recorded that `LOCAL_TRUST` currentness rests on its declared no-common-rollback premise, which a witness in the same home does not establish. Q-H1 asks what Phase H claims for each class.

**Bindings** (identities at drafting, `dabe4a6b2329d3999ab6cb8b5b1f66f9645866cb`).

| Binding | Identity |
|---|---|
| governing protocol | SSDP 7.2.1, resolved from `PROTOCOL-RELEASE-STATE.yaml` (public source `aaeaf8b6…`, recovery `efdd1b59…`) |
| accepted architecture | Manual `orchestrator/docs/ssds-8.0-architecture.md`, blob `2a68b0b2a96ce116101913c7e6e974ed117dfbf4` |
| governing workplan | G2 workplan blob `5d0fe153ce6f6f47c22c178ac4bae4fef9868506` (revision 21) |
| mechanism input | catalogue blob `40760a7734a95dfdb6a04ace68c329c36527dbb7` (binds only through the register) |
| discriminator source | `qualification/ssds80/G2-S4-FINDING-INDEX.md` blob `231717f4e4f52073764410fc1ecbee08bb1e980d` (group 8: none named) |
| stakeholder record | blob `52093d1955e4138125a60ea6f2ea4444ffbaa6ca` at drafting (items 1-187); item 188 is added with this revision |
| carried disclosures | Phase F exit evidence blob `7bd4dac5338259fb26d25c0b759dac85dab59bb9` §5; L10/Phase G readiness blob `f8ee31fa7029dc7031788f41f509a31b287d83e3`; Phase G plan blob `66392cacc2d35b5cfdfce2acc4754ec3530461bd` §6; gate-lift plan blob `31532a24a42ab1a327e16dbcbbdc0f39c1dbf3bf` §6 |
| live real ledger | `ssdp-shadow-3`. Phase H reads and writes it in no step (§8); F1 still refuses everything the gate-lift added there |
| PEM | cold. The G2 workplan's basis (`main` at `af04557`; HAS PC-001, DS-001, SP-001, SP-002, FF-001) stays the recorded basis. Reopen triggers: a step that replaces or consolidates mature Phase D-G machinery (H1 extends the ledger's append path, so its detailing checks this trigger), or a recurring failure family. SD-59 itself came from such a family (four Reviews whose containment findings each moved to a new filesystem edge), so §8's simplification trigger is named for H6 |

**What Phase H does not build** (each later owner's, with reason):
- campaigns and live measurement (G2 workplan §5.1 item 7). The G3 package reports criteria 9 and 10's live reports as **unexecuted** (§5.5); Phase H cannot supply them;
- anything U1-U4 gate (G2 workplan §5.7); SC-U4 stays open;
- any change on a real ledger, any F1 lift, any cutover (G4), any change to `PROTOCOL-RELEASE-STATE.yaml`;
- any purge of a real ledger's ref or objects: §24.2 step 5 needs G5's operation-specific authorization. Phase H runs the incident drill on fixture ledgers only;
- step 13c, the ledger's maintenance (deferred with its trigger, SD-346);
- the challenges and findings SD-365 keeps at their owners. Phase H uses them where they bear on a harness (F-G13C-1 on durability, SD-348/357/361 on disk limits) but does not take them over.

## 2. Placement

The component table of Phase D plan §2, as Phases F and G and the gate-lift filled it, stands. Phase H fills owners as follows (Manual §26.1; dependency direction `Content, Analyzers <- Derivation <- {Admission, Interface, Dispatcher}`).

| Owner | Gains in Phase H | Register rows |
|---|---|---|
| `ledger` | the ref restore (F47): restoring a recoverable suffix and moving the ledger ref past a corrupt suffix, under a named extension of fitness B1 (§5 HR2); the witness kinds Q-H2 selects; the reading of a surfaced authenticated chain that conflicts with an admitted abandonment (§23.8's "abandoned entries later surface" row) | §5.7, §23.3, §23.8 |
| `admission` | §5.7's recovery route under `INTEGRITY_HALT` (F50): a human-gated `FORK_RESOLUTION` or `LEDGER_LOSS` abandoning the chain from the faulty position `k`, appended after `k - 1`; `REPLICA_REDESIGNATION` admitted (today refused in every state, SD-75); `LINEAGE_MIGRATION` admitted with the equal-state qualification (SD-76) | §5.7, §23.8, §24.2 |
| `derivation` | the integrity obligation for a surfaced abandoned chain; the equal-state comparison (derived state, effective structure included, up to a renaming) as a pure function | §23.8, §24.2 |
| `interface` | the operator commands that start a restore, a recovery request and the incident drill, through the existing human-request path; no new authority | §24.2, §25.1 |
| `dispatcher` | nothing new; it is a target of the fault and adversarial harnesses | — |
| tests and harnesses (`orchestrator/tests/ssds/`) | the failpoint harness (§5 HR1), the hostile-environment harness (H6), the adversarial-input and privacy harness (H7), the fitness-under-attack mutants (H8), the resource harness (H9). None is imported by production code | §24-§26 |

Every new operator file goes through the existing atomic-publish writer (SD-59 (1)). No production module reads an environment variable, the clock or the network to enable a failpoint (fitness §26.2).

## 3. Steps, in order

Each step is detailed (owners, readings, tests, fail-closed rules) when it starts, checked by a fresh same-family reviewer, built, and checked again, as in Phase G. Each step closes with its tests, Core's suite, the full SSDS suite at three jobs and `git diff --check`. No step starts before the stakeholder accepts this plan and authorizes it (Q-H5).

| Step | Builds | Source | Notes |
|---|---|---|---|
| **H1** the ref restore | `ledger`'s restore of a recoverable suffix (§23.8 row 1: "ledger ref rewound, suffix recoverable"), from a replica or clone that holds the authenticated suffix; Admission stays halted until the restore completes; the restored chain re-qualifies; the high-water mark is never lowered. Fitness B1's Git-writing exception gains exactly the restore (HR2) | SD-75; Phase F F47 | before any fault harness exercises restore (SD-75) |
| **H2** recovery under `INTEGRITY_HALT` | §5.7's route: the gate admits a human-gated `FORK_RESOLUTION` or `LEDGER_LOSS` abandoning the chain from the faulty `k`, appended after `k - 1`, which moves the ref off a corrupt suffix through H1's restore; F51's trial qualification extended to that append; §23.8's "authoritative replica lost" row (restore from a replica extending the highest observed checkpoint, `REPLICA_REDESIGNATION`, else `LEDGER_LOSS`) and "abandoned entries later surface" row (never merged; evidence with an integrity obligation; may ground a challenge to an attestation) | SD-75; Phase F F50, F51; Phase F exit §5 | the gate table of F50 gains its `INTEGRITY_HALT` row |
| **H3** witness kinds (if Q-H2 (a)) | the `GIT` witness kind of Manual §23.3 ("append-only Git refs"), read and written through the ledger's existing Git readers and the append's writer, on local bare repositories on this host; `TEAM` `(3, 2, 2, 0)` and `HARDENED` `(4, 3, 3, 1)` genesis and qualification at those witnesses | Manual §23.3; §10 finding S-1 | the "separately administered hosts" premise is not met on one host, and the status views say so (Q-H2) |
| **H4** faults beyond group 4's | the failpoint harness (HR1) over every durable write and publication step: the ledger append, checkpoint and retirement-statement writes, high-water updates, the atomic-publish writer, the Dispatcher's journal and workspaces, the publisher's compare-and-swap and fence commits, and H1-H2's restore and recovery appends. For each failpoint: crash, restart, and the oracle (ledger-only replay plus qualification) agree with the register; the catalogue's "currentness and recovery" and "known loss" case lists run in full at the witnesses H3 provides (or at fixture witnesses under Q-H2 (b)); crash and concurrent-reader high-water monotonicity | catalogue §31.4 (cases only); register §22, §23; Phase D Review `b341109` | the oracle is ledger-only replay with the integration host disconnected (catalogue §31.4) |
| **H5** the replacement lineage | §24.2 step 5's "confidentiality required" branch on fixture ledgers: settle the old head; re-encode records with sensitive fields replaced; map commit identities when product history moves; hold the pseudonym mapping in private operator state; `LINEAGE_MIGRATION` binding the new genesis to the old lineage's last admitted head digest; the equal-state qualification; the retirement statement held by `q_a` old witnesses, so a stale mirror reads `RETIRED`; participants' high-water marks for the old lineage frozen (F49). The incident drill records the retention weighing (§24.2 step 4) and the disclosure of what yields (step 6). No purge (G5) | SD-76; Phase F F49, F64 | `REDACTION_NOTICE` (rotation suffices) stays as Phase F step 7g built it |
| **H6** the hostile environment | one harness per SD-59 class (§1), each asserting the claim Q-H1 assigns to it: defended (a refusal before any effect), detected (qualification or an integrity finding names it), or out of the declared model (disclosed, with the harness showing what happens) | SD-59 (2); Phase D Reviews' Phase H items; Phase G §6 ("hostile-filesystem cases beyond GR5's") | §8's simplification trigger applies; F-H-1 (§10 S-6) is its first known case |
| **H7** adversarial input and privacy | adversarial and malformed records, envelopes and branches inject no action (§25.4, T1); instruction-like evidence stays inert (T3); unknown executable content is never executed or deserialized to classify it (T2); `SECRET_DETECTED` over every string-valued field and every `LEDGER`-store object, including the known-credential patterns and the entropy default (§24.1 item 2); no secret or private telemetry reaches the ledger or a repository (§24.1 item 3); inspection and export views give the strongest safe aggregate (§25.4); input-size bounds at every boundary (§25.4, the delegated limit values recorded where they are set); human decisions need the declared mechanism (§25.1) | §24.1, §25.1, §25.4; catalogue §31.8 | |
| **H8** fitness, Core independence and prompts | the §26.2 fitness checks under attack: mutants that try to evade the static sensors (dynamic import, `importlib`, `__import__`, attribute access, `exec`), each either caught or recorded as a sensor limit (fitness checks are sensors, not architecture truth); PC-001: Core's own suite and the frozen-profile tests in a fresh environment with SSDS not installed; SSDS installed changes no Core prompt for version-bound work | §26.2; catalogue §31.8; PC-001 | the fresh-environment run needs package-index network access, asked at the time (§8) |
| **H9** resources and scaling | the disk cap and floor (SD-343, SD-344) under concurrent writers and task runs, measured against the known limits SD-348, SD-357 and SD-361 (Q-H4); the memory ceiling; Git durability under process crashes, with F-G13C-1 (Q-H3); scaling of derivation, qualification and admission with ledger length and witness count, recorded as measurements, not claims | Phase D Review `b341109`; SD-343 to SD-349, SD-357, SD-361 | measurements on fixture and scratch ledgers only |
| **H10** exit and the G3 package | Phase H's exit evidence; the G3 package of G2 workplan §5.5 (each phase's implementation Review; each group's executed results at its real owners, discriminators included; Phase F's classified differences with their Reviews; criteria 9 and 10's live reports reported **unexecuted**); one frozen candidate; the different-family Review (§5.1 item 5); the stakeholder's acceptance of the exit | G2 workplan §5.1 item 5, §5.5 | a PASS accepts nothing; G3 is the stakeholder's decision |

**Order.** H1 and H2 come first because SD-75 requires the restore and the recovery route before the fault harnesses exercise them. H3 comes before H4 because the currentness and known-loss cases need quorum witnesses. H5 needs H4's crash coverage of the retirement statement. H6-H9 are independent of each other and may run in any order after H4. H10 is last.

## 4. Acceptance: groups, cases and expected-value sources

| Group | Cases | Expected values from |
|---|---|---|
| 4, remainder | every failure point the H4 inventory lists beyond Phase F's named ones; catalogue §31.4's "crash windows", "currentness and recovery" and "known loss" lists in full; the restore and the recovery rows of §23.8 | register §22 and §23 (S5 §22 `publication_classification`, S5 §23 `qualification_states`, `loss_bounds`, `deployment_classes_sound`); Manual §5.7, §22.4, §23.4-§23.8 |
| 4, confidentiality | catalogue §31.4's "confidentiality" list: credential-like and high-entropy values rejected; the incident drill (settle, rotate, re-encode, equal derived state up to renaming, retirement statement, stale mirror reads `RETIRED`, purge only with operation-specific authorization, retention weighing recorded); a value in `main` history routed to a new repository | register §24 (inspection); Manual §24.1, §24.2 |
| 8 | catalogue §31.8: no secrets or private telemetry in the ledger or repository; adversarial records inject no actions; instruction-like evidence stays inert; human decisions need the declared mechanism; inspection views give safe aggregates; §26.2 fitness checks (under attack); Core's suite and frozen-profile tests pass without SSDS installed (PC-001); SSDS installed changes no Core prompt for version-bound work | register §25, §26 (inspection); Manual §25, §26.2, §26.3 |
| SD-59 classes | one case per class (§1), asserting the claim Q-H1 assigns | SD-59; Manual §23.1 (currentness under the declared witness model), §25.2 (a compromised key is outside the trust model) |

Group 8 has no Review-named discriminators (G2 workplan §5.3). Each case above still carries a negative discriminator: a shallow implementation that passes it and a correct one that fails it is named in the step's detailing, or the detailing records why none exists (Manual §31.2). A case not executed is reported unexecuted, never passed.

## 5. Readings

- **HR1 — Failpoints.** Phase F tested its crash windows by patching a production call site in the test (for example `ssds.admission.engine.write_checkpoint` raising `OSError`) and restarting the real owner (`test_phase_f_step6b`). Phase H keeps that form: a failpoint is a test-side substitution at a named production call site, followed by a fresh process or a fresh owner object, with the real owner executing both before and after. Production code gains no failpoint switch, so no production module reads an environment variable or file to enable one (§26.2). This meets Manual §31.1's "deterministic failpoints with the production owner executing". A crash inside a single system call (a torn write) cannot be produced this way; H9 measures what the filesystem and Git give, and Q-H3 decides the claim.
- **HR2 — The restore's fitness extension.** Fitness B1 lets only named modules run a writing Git subcommand (`GIT_WRITERS` in `orchestrator/tests/ssds/fitness.py`: the ledger append, the publisher, the Git-envelope transport and the rerun-commit writer). SD-75 names one extension: the Ledger Store's restore. H1 adds exactly one module (or one function inside `ssds.ledger.append`, whichever the detailing shows is smaller) and no other writer. The restore moves only the ledger's own ref, never a governed ref or file (G2 workplan §5.1 item 2).
- **HR3 — The equal-state qualification.** §24.2 requires that "the replacement derives the same state, effective structure included, up to the renaming". H5 reads this as: derive both lineages at their last admitted heads, apply the private renaming (commit identity map and pseudonym map) to the old lineage's derived state, and compare for equality. Any difference refuses the `LINEAGE_MIGRATION`. Equality is computed by derivation (a pure function); the renaming maps are inputs from private operator state and never enter the ledger.
- **HR4 — Fixture ledgers only.** Every Phase H harness runs on fixture or scratch ledgers in a scratch SSDS home. Real-ledger windows are outside this plan (§8).
- **HR5 — Out of model is not passed.** A threat class that Q-H1 places outside the declared model is disclosed in the exit evidence with what the harness shows. It is never reported as defended.

## 6. Fail closed until built

Until H1-H2, the gate refuses every recovery kind under `INTEGRITY_HALT`, `REPLICA_REDESIGNATION` stays refused, and a restore is an operator action outside SSDS (SD-75). Until H5, `LINEAGE_MIGRATION` stays refused (SD-76). Until H3 (or under Q-H2 (b) permanently for Phase H), a genesis declaring a `GIT` or `LOG` witness admits, but those witnesses read as unreachable, so a `TEAM` or `HARDENED` ledger qualifies `UNQUALIFIED` and Admission appends nothing (§10 S-1). Each fails toward "not supported", never toward support.

## 7. Questions for the stakeholder

**Q-H1. What Phase H claims for each SD-59 threat class.** SD-59 lists six classes outside Phase D's boundary, and the `b341109` Review added two. Some cannot be defended by a process running under the same account. An actor who can write the home or the operator's account can sign with the operator's keys, which Manual §25.2 already puts outside the trust model.
- **(a) Recommended: classify each class first, then build its harness.** Each class is placed as defended (refused before any effect), detected (qualification or an integrity finding names it, relying on witnesses outside the home), or out of the declared model (disclosed). The draft classification is: home or account write access, out of model, except that a rewrite of ledger state is detected through witness quorum when the witnesses are outside the home; check-then-write replacement, defended where a descriptor-based check exists and otherwise disclosed; mount and bind aliases, detected where identity checks see them, otherwise disclosed; hostile global Git configuration, templates or hooks, defended by running every Git subcommand with a pinned environment that ignores global and system configuration (the product readers and the publisher already do; the ledger's own Git runner does not, finding F-H-1 in §10 S-6, so H6 extends it); filesystems that defeat atomic rename or fsync, out of model (Q-H3); a coherently rewritten private cache, detected, since checkpoints are re-keyed from the ledger before use (Manual §5.9); high-water monotonicity under crash and concurrent readers, defended; resources, measured (H9). The stakeholder accepts the classification with the plan.
- (b) Defend every class. Not realizable for account-level write access without a separate privilege boundary, which the Manual does not have.
- (c) Disclose every class without harnesses. Cheapest, but leaves the classification untested.

**Q-H2. Witness kinds for the quorum cases.** Manual §23.3 declares three witness kinds; only `FILE` is built (§10 S-1), and `TEAM` and `HARDENED` forbid `FILE`. Phase F ran its quorum cases with test-only fixture witnesses (F53).
- **(a) Recommended: build the `GIT` witness kind (H3) and run the quorum cases at it,** on local bare repositories on this host, with no network. The production owner then executes them. The "separately administered hosts" premise is not met on one host; the status views and the exit evidence say so. `LOG` stays unbuilt and disclosed.
- (b) Fixture witnesses only, as in Phase F. No new production code, but the quorum cases stay mechanical evidence (DS-001), which weakens group 4 for G3.
- (c) Build `GIT` and `LOG`. `LOG` needs a transparency-log service, which this host does not have.

**Q-H3. Durability that rests on the host (F-G13C-1).** The host's Git (2.34) does not fsync refs, a known limit SD-349 accepted for Phase G. Phase H's failpoints simulate process crashes, not power loss or a filesystem that reorders writes.
- **(a) Recommended: claim process-crash durability only.** Record that durability against power loss rests on the host's Git and filesystem. Carry "Git at least 2.36 with `core.fsync` configured" as an environment condition for G3 or for any later real-ledger use.
- (b) Require a newer Git on this host before H4, so the claim covers ref durability too. This needs a toolchain change outside the repository.

**Q-H4. The disk-limit known limits (SD-348, SD-357, SD-361).** The disk gates run per process and before each operation, so concurrent writers, and a task run with its completion writes, can overshoot.
- **(a) Recommended: measure and keep them as known limits.** H9 measures the worst overshoot the harness can produce and records it beside the limits.
- (b) Build a cross-process reservation in the SSDS home, so the cap holds across writers. This is new D4 machinery and a new shared file under SD-59's writer rules.

**Q-H5. How steps are authorized.** Phase G authorized each build separately ("Build 13a", "Build 13b").
- **(a) Recommended: the same.** Each step is detailed and checked when it starts, and built only on the stakeholder's yes. Within one approved step, Claude may proceed autonomously while the stakeholder is away.
- (b) Approve H1-H4 as one block after this plan is accepted, so work continues across steps without stopping.

## 8. Authorization, reopen and stop

- SD-366 and SD-367 authorize this draft and its checks only. Accepting the plan and building each step are the stakeholder's decisions (Q-H5).
- No real-ledger access, external repository access, live model call, campaign or push happens under this plan. Each would come to the stakeholder first. H8's fresh-environment Core run needs network access to the Python package index only, as the installed-product run at the joint exit did (SD-354); it is asked when H8 starts.
- A register row that fails at its real owner, or a needed behaviour with no row, returns to Stage S. A Manual decision that fails in practice reopens G1 (G2 workplan §5.6).
- A failure family that recurs after a repair triggers simplification before another additive repair. For H6 this is named in advance: SD-59 came from four Phase D Reviews whose containment findings each moved to a new filesystem edge. If H6's findings start moving edge to edge, the step stops and the class's claim returns to the stakeholder under Q-H1.
- Any breach of the shadow boundary (G2 workplan §5.1 item 2) stops Stage D and goes to the stakeholder.

## 9. Plan and step review record

**Revision 1 (2026-12-21).** Drafted under SD-366 and SD-367 (record item 188) from the survey in §10, at `dabe4a6b2`. Not checked yet.

## 10. Survey record (revision 1, read-only; code at `dabe4a6b2`)

Sources read: G2 workplan §5.1-§5.6 and the `phase_h_handoff` front matter; SD-59, SD-75, SD-76; Phase D plan §9's Phase H items; Phase F plan F47, F49-F53, F64, §6; Phase F exit evidence group 4 and §5; Manual §5.7, §23, §24, §25, §26.2, §26.3, §31.1, §31.2; catalogue §31.4 and §31.8; the L10/Phase G readiness report's disclosure rows; the code owners listed below.

- **S-1. `GIT` and `LOG` witnesses are not built.** `ledger/qualification.py` builds only `FileWitness`. `WitnessModel.validate` accepts `GIT` and `LOG` kinds, and the reader returns nothing for them, so they read as unreachable. `TEAM` and `HARDENED` forbid `FILE` witnesses. Phase F plan §2 placed "witness checkpoint writing for the witness kinds Phase F uses (append-only Git refs and append-only directories)" in `ledger`. Phase F used fixture witnesses for its quorum cases (F53) and one replica per ledger (F3). No later plan or disclosure names an owner for the `GIT` and `LOG` kinds. Q-H2 asks for one.
- **S-2. Crash injection precedent.** Phase F's crash tests patch a production call site and restart the real owner (`test_phase_f_step6b.CommitPoint`). There is no failpoint mechanism in production code. HR1 keeps that form.
- **S-3. Secret detection is built at Admission.** `SECRET_DETECTED` is raised in `admission/checks.py`, `request.py`, `genesis.py`, `lifecycle.py`, `ruleset.py`, `authenticate.py` and `engine.py`. A separate entropy check is in `derivation/conformance.py`. H7 qualifies coverage over every string-valued field and every `LEDGER`-store object; it does not rebuild the checks.
- **S-4. Git writers.** `GIT_WRITERS` in `orchestrator/tests/ssds/fitness.py` names four modules. H1 adds exactly the restore (HR2).
- **S-5. Recovery gate.** `admission/engine.py` refuses every kind under `INTEGRITY_HALT` and `RETIRED` ("§5.7's route waits for F47's ref restore, Phase H"), and `REPLICA_REDESIGNATION` has no admissible state. `LINEAGE_MIGRATION` and `REPLICA_REDESIGNATION` have field checks in `admission/lifecycle.py` (Phase F step 7g).
- **S-6. Finding F-H-1: the ledger's own Git runner reads the user's global configuration.** `ledger/append.py` `_environment` keeps `HOME` and sets `GIT_CONFIG_NOSYSTEM` but not `GIT_CONFIG_GLOBAL`, and `_git` passes no `core.hooksPath` override. The product readers (`content/git.py`), the product fetch (`_product_environment`, `_PRODUCT_HARDENED`) and the publisher (`admission/publish.py`) do ignore global configuration and hooks. A probe in a scratch directory reproduced the ledger's environment shape (`HOME` set to a directory whose `.gitconfig` sets `core.hooksPath`, `GIT_CONFIG_NOSYSTEM=1`): `git update-ref` on a bare repository ran that directory's `reference-transaction` hook twice, with Git 2.34.1. `git init` likewise reads a global `init.templateDir`. So a hostile user-level Git configuration runs code on every ledger append and can seed hooks into a new ledger repository. SD-59 (2) places hostile global Git configuration outside Phase D's boundary, so this is a Phase H item, not a regression of an accepted guarantee. H6 owns it under Q-H1. The repair is small (the same pinned environment and `-c` overrides the product readers use), and the stakeholder may authorize it ahead of H6.
- **S-7. Host.** 32 CPUs, 62 GB of memory; the root filesystem was 96% full at drafting (36 GB free). H9's measurements and the full suite stay within the disk cap and floor (SD-343, SD-344).

**Scientific-inspectability note.** Phase H's work produces no realized scientific results and prepares no scientific gate evidence; its outputs are qualification evidence about the orchestration system. Its consequential choices (the failpoint list, the threat classification, the witness kinds) are stated in §3, §5 and §7 and are proposed until the stakeholder accepts them.
