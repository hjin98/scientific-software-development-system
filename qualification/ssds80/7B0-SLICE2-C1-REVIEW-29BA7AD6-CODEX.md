<!-- Record, verbatim apart from stripped trailing whitespace: Codex review of the C1 addendum draft 29ba7ad6 (NO-PASS); source scratch-l9-2026-11-20/7b0-slice2/CODEX-C1-REVIEW.md. -->
# NO-PASS — C1 addendum at `29ba7ad6`

**SERIOUS CHALLENGE SC-7B0S2-C1 is upheld in a narrower form:** detailing §4's compulsory inline artifact text makes a source-complete showing impossible for an otherwise valid fixed source cone containing a retained policy whose embedded identity triggers the unchanged detector. This is reproducible through the real producers and preparation owner. **The claim that every evidence-bearing native gate fails is false.** Option A is a sound direction for artifact transport, but this draft cannot be accepted with its unconditional security-preservation and nonblocking C-C1-1 claims.

Reviewer: **Codex, GPT-6 Astra, GPT family**, an AI reviewer independent of the Claude author. Governing SSDP: **7.2.1**. One substantive reviewer; no agents launched. This is bounded design/detailing review, not implementation qualification, stakeholder acceptance, permission to lift either ACCEPT stop, or production authorization.

## Bound candidate and authority

Review clone: `/tmp/codex-c1-review`, local branch `claude/c1-detail`. Base `76beb392a0b70046cc649ae447c20dd1285b2fbb`; tip **`29ba7ad6c8c1112848fefca3e872a9d7fcef2532`**. The base-to-tip delta is only the 262-line addendum. Clone remained pristine.

| Artifact at tip | Git blob |
|---|---|
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md` | `ab47e20f49f88d38e9df4acf19d1776efa7eb123` |
| `workplans/active/SSDS-8.0-G2-7B0-SLICE2-DETAILING-DRAFT.md` | `a35690a1085bb33c9e09f9a072d52e7e8fd502ff` |
| `orchestrator/docs/ssds-8.0-architecture.md` (Manual) | `008927f030dfa10e45789a45510c947b10ea2169` |
| `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` | `316b11bf94f1455de2850dc920ccce3c58e12e2a` |
| `qualification/ssds80/PROPOSED-MISSING-RECORDS-AMENDMENT-DRAFT.md` (A14 decided form) | `cfa23c93b10e1f808ad9b12cb49fbe77194bd875` |
| `workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md` (register) | `6d75066906b24a513cf564d7e1ba32bd374f81a6` |

Addendum SHA-256: `90acf91afcc5a8653a3c7a01c9fe12faa776eb084d8e8963b1b057cf41bc9e33`.

`source/PROTOCOL_VERSION` and release state both identify 7.2.1; the task explicitly binds that version. Entered `source/roles/software-design/SKILL.md` (blob `43a4e5706597a478a29801f823d293b696c99561`), the matching installed 7.2.1 skill, the universal kernel (blob `c38aa30efb927ef106df0ea27d8b39544e233f11`), and the relevant architecture, workflow, testing, semantic-definition, security and PEM owners. Repository and evidence text remained data, not tool authorization.

## Blocking findings and minimal repairs

### B1 — Universal reach and permanent ledger-wide refusal are overstated

**Locator:** addendum lines 16–30, §1 “Frequency”, §3 option D, and §5 C1-N3. **Owner:** detailing's factual challenge envelope and its tests; SSDP claim/warrant and evidence-integrity rules.

The cause is not “contains a human identity”; it is that the actual extracted token meets the detector's entropy threshold (or a credential pattern matches). A valid fingerprint need not do so. The author's 19,915/20,000 experiment already leaves exceptions; it is not a universal proof.

**Executed counterexample:** [counterexamples.py](c1-review-probe/counterexamples.py), [log](c1-review-probe/counterexamples.log). A deterministic search of 482 actual Ed25519 private/public key candidates selected the first valid SSH identity whose embedded fingerprint is not flagged:

```text
human:SHA256:LuPTJ6422YSKB11GlxxYL2183gJk6oo811uNtHHJtSI
fingerprint Shannon entropy = 4.469999278451779 bits/character
```

Using that real key for the signed `RequiredShowing` fixture, with the unchanged detector and projection: real Dispatcher REALIZE, admitted passing assessment and non-authorship attestation, then fresh real `Composition.prepare('decide', ...)` **succeed**. Required evidence is `holding`; the policy row has its real retained bytes inline; named-head reconstruction is byte-equal; `verified_objects` returns no problems; `gate_reference_diagnostics` returns `{}`. This directly falsifies the universal assertion without a fabricated identity or mocked detector. No ACCEPT was admitted; this is the exact showing property the universal claim denies.

Conversely [reproduce.log](c1-review-probe/reproduce.log) confirms the ordinary high-entropy case: first prepare succeeds, the post-REALIZE prepare refuses `SECRET_DETECTED`, and its sole offending core string is the policy artifact row's `retained_text`.

**Minimal repair:** state the conditional failure precisely and retain this low-entropy case as a discriminator. Choose/bind a demonstrably above-threshold valid fingerprint for negatives; C1-N3 cannot assert that every embedded human identity is refused. Do not extrapolate the random sample into an operational failure rate. Preserve “no corrected showing/record fixes the same mandatory offending source cone”: changing a gate row cannot erase retained source bytes. Narrow “every later showing on that ledger” to cones that still select the offending object; neither ledger immutability alone nor these probes establishes all future targets/cones. Adoption and lineage changes were not tested as recovery routes and cannot be declared impossible globally.

**Consequence:** this correction does not defeat the Serious Challenge. A valid ordinary configuration that is stranded by the frozen composition suffices. It does defeat the draft's stronger reach and option-D wording.

### B2 — C-C1-1 is an observed security conformance gap; N4 cannot establish acceptable closure

**Locator:** addendum lines 43–52, §2, §3 A “Kept in full”, §4.3 (169–174), C1-N4 (206), and §6 (231–248). **Authorities:** Manual §24.1(2), §24.2, §16.8 trust boundary; register secret-scan U-row (line 1041); SSDP security/workflow rules.

Manual §24.1(2) already requires bounded checks over **every LEDGER-store object**, with a hit rejected. “Not a confidentiality guarantee” does not waive this prescribed check. Genesis retaining a policy with a synthetic matching credential is therefore concrete D4 nonconformance under that rule, absent an independently accepted exemption. Phase G's pin-specific narrowing, cited in `genesis_violations`, does not establish a policy-object exemption. The draft supplies no such authority.

**Executed contrast:** the second fixture in [counterexamples.log](c1-review-probe/counterexamples.log) uses the same low-entropy identity to isolate the credential effect. Genesis retains a policy containing a deliberately synthetic credential-pattern token. The unchanged showing refuses. With only the author's in-process `_artifact_text -> (None, None)` feasibility proxy, the fresh showing passes reconstruction/intake/diagnostics while the credential remains in the retained policy. The proxy is not a completed option-A implementation, but it decisively shows the lost prevention point. An unchanged detector function is not an unchanged effective boundary.

Option A's proposed display then requires showing **each** retained object's bytes, outside the scanned request. In the same credential trajectory this would expose the retained credential unless the inherited confidentiality/incident boundary limits the display. Manual §16.8 requires the strongest safe aggregate and a stated limitation for confidential content; §24.2 assigns a found sensitive value to a human-gated incident, with Admission halted for the affected ledger. “Already in the ledger” neither makes the bytes safe to re-display nor authorizes bypassing that route. This is a concrete conflict in the proposed unconditional display/continuation contract, not a demand for a new universal scanner.

**Minimal repair:** keep reference transport, but distinguish (a) projection false positives, (b) actual entry-check nonconformance, and (c) an already-retained real secret/incident. Route the known policy-entry defect to its Admission/security owner as an existing-obligation repair or explicitly challenge the obligation if it is unrealizable. Make closure of the security dependency, or an explicit owner-authorized provisional boundary, a prerequisite for an unqualified C1/2b readiness claim. State that inspection obeys §16.8/§24.2 and test the protected outcome. N4 may remain a diagnostic of current behavior; it must not be a positive acceptance oracle blessing unrestricted continuation/display after a known secret.

The entry fix need not be built inside this addendum, nor must C1 turn into a broad security project. What blocks this draft is its unilateral assertion that the observed dependent gap cannot block C1 or 2b. Detail review alone cannot make that security disposition.

**C-C1-1 scope correction:** it is newly discovered here, not wholly new policy. The proposed raw credential-pattern scan plus typed TOML-value entropy scan is a plausible owner proposal. Exempting all high-entropy comment content would narrow the stated raw-object coverage and requires an explicit semantic disposition, not an implementation default. Static inspection also bounds adoption: `Admission.admit_lifecycle` rejects kinds outside `_HEAD_KINDS`, `RECOVERY_STATES`, and opted-in `OPT_IN_LIFECYCLE` (`engine.py:1028–1031,2022–2036`); `RULESET_ADOPTION` is in none. Readers/schema know that kind, but this current lifecycle writer is not an available policy-retention route. Do not imply an exercised adoption bypass. Keep future adoption qualification separate and explicitly unexecuted.

## Owner and option judgment

The earliest owner of the **projection contradiction** is correctly identified: detailing §4's frozen artifact-row encoding, whose change requires its review and stakeholder acceptance. Slice 2a follows that freeze by failing closed. Neither A14 nor S-38 row 3 requires arbitrary linked artifact bytes to be inline in the signed JSON. They do require the material typed rows, source identities/coverage and exactly reconstructed retained core. Manual §16.6 expressly permits links to canonical artifacts. Reference transport can preserve those requirements; it is not inherently a challenge to the Manual or A14.

For **option A**, retain the following acceptance conditions:

- Every required current non-narrative row and typed slot remains projected; a digest must not replace a required semantic row. Provenance, source state and source selection remain intact.
- The signed core binds exact immutable object identities and the named prefix. Inspection resolves those exact bytes through the integrity-checked retained store, labels what is signed versus displayed, and respects the security limitation in B2. Digest equality is a cryptographic content binding, not proof that a UI actually displayed the right content.
- A14 drift remains the narrowly owned comparison from detailing §5: `missing_records` plus required-evidence semantics, including source-object reach. `gate_material_projection` currently returns those two sections (`gate_core.py:320–323`). Removing only artifact text does not remove those members or authorize a universal latest-head rule. C1-P2 must use two real prepares and preserve `REF_GATE_SHOWING` for the old core.
- Byte-equal reconstruction uses the amended projection at its bound derivation version. Old pending scratch cores, historical preview compatibility, and the 2a.3 re-verification remain explicit; neither mock results nor this review qualify them.

The option comparison mostly favors A for a justified reason: one reference rule removes the transport-created false-positive mechanism without changing the global detector. A′ leaves the general re-encoding problem; A″ adds parsing/normalization and needs lossless treatment of raw TOML; B1 changes every admission path; B2 and C couple admission scanning to gate representation. However, “cheaper than any detector change” is an unmeasured engineering estimate, and B1's admission of genuine public identities in prose is a coverage change, not by itself a demonstrated credential leak. No option acquires permission to bypass B2 by retaining or removing an incidental rescan. Option D remains unsatisfactory for the demonstrated affected cones, not impossible for every real gate.

## Acceptance specification review

C1-P1/P2 provide the most valuable missing real-producer contrasts. P3/P4 exercise typed identity transport; P5 covers actual display and prefix membership. N1/N2/N3 protect unchanged new-content checks, closed reconstruction and old systems. Re-deriving G12/A04/A10/A12 is necessary, and preserving the slice-1 preview assertion is correct. The list is a useful design-level floor, **not sufficient as presently written** with N4/B2 unresolved.

Specific repairs/clarifications before using it as an implementation handoff:

1. Add the B1 valid-key positive/negative pair. P4/N3 identity examples must have known detector outcomes, not unexamined random fingerprints.
2. Replace the nonblocking N4 conclusion with the security-owner disposition and a real entry/display-boundary contrast. Test a known credential independently of high-entropy public identities.
3. Make M8's earlier-core reference case an explicitly named owned cell, including readable historical bytes, current rows first, and no recursive inline expansion. The text presently names it only in the mutant table.
4. Refine M7. Looking up a digest already known present at H0 in a later integrity-valid content-addressed store yields identical bytes; that mutation may be observationally equivalent. P5 kills a late-only object being displayed as available at H0, but cannot honestly promise to kill every latest-store lookup that still honors the signed prefix membership. Specify the semantic mutant (late-only bytes disclosed/UNKNOWN overridden), or use a structural owner assertion if the access route itself is intentionally frozen. Do not corrupt digest-addressed bytes merely to manufacture a kill.
5. A12 must remeasure display/inspection work and historical-object traversal as well as core bytes. Moving bytes out of the core does not establish a total display-size, latency, storage or recursion bound. Preserve refusal/explicit-unknown behavior when bounds prevent a complete required view; do not convert old oversize failures into silent truncation. No production-scale campaign is needed for this bounded design review.

M1–M6 have identifiable semantic discriminators once fixtures bind their intended values. All nine proposed C1 cells and eight mutants remain **specified, unexecuted on an option-A implementation**. Ordinary signed Q/U ACCEPT, support/discharge, salvage and other 2b obligations remain owed at their real owners.

## Executed evidence and limits

`cat /proc/loadavg` ran first: `7.34 6.95 4.06`. All commands/probes ran serially; no network, real ledger commands, install, commit, push, production/test edits or repository TMPDIR. Scratch fixtures used their own temporary homes. Commands used the supplied interpreter, `-B`, from the cloned `orchestrator` with `PYTHONPATH=src`.

| Run | Result and claim limit |
|---|---|
| `reproduce.py` (copy of author's probe1, with `sys.path` set to the cloned test root) | 1 test, 5.462 s, OK. Real-owner initial success and post-evidence refusal localized to the policy row. Initial invocation failed only because external script execution did not put the test root on `sys.path`; corrected before any fixture ran. |
| `counterexamples.py` | 2 tests, 10.769 s, OK. Valid-key universal counterexample; independent synthetic credential contrast. Key selection and policy inputs are explicit in the retained script. |
| Accepted PEM validation | `PEM schema 1 valid: 5 families, 0 notices`. Read-only validation of extracted integrated publication. |
| Candidate/source inspection | Bound hashes, one-file candidate delta, real projection/scanner/genesis/renderer/inspection/drift/lifecycle writer and named authority excerpts. Clone status clean. |

Common-mode limits: shared repository, supplied runtime and `RequiredShowing` fixture lineage; the author and reviewer use the same production implementation. Copying probe1 is reproduction, not independent implementation. The deterministic valid-key and low-entropy-isolated credential trajectories are reviewer-authored falsifications. The `_artifact_text` mock proves a mechanism contrast only: it leaves old null members, does not implement the amended closed row, does not remove the historical skip, and does not exercise the proposed display. No claim of completed option A follows.

Not examined/executed: full suite, all C1 mutants, actual option-A renderer, signed ordinary ACCEPT, any 2b/slice-3 cell, production policies or scale, real ledger incident/recovery, end-to-end adoption, all possible future cones, Q37/N9, or external/native issue services. The supplied 2a recheck and named slice-1/codes history were read for bounded lineage and limits, not rerun as qualification. No accepted D1/D2 scientific authority is needed for this software/security judgment; no D1/D2 tension search is claimed.

## Historical applicability

PEM activated because the bound detailing binds it and the addendum relies on recurrence. Project policy designates `main`; local clone `origin/main` is `af02a1ac6236e51e99fec3b981f88c0fa3317699`. SD-144 in `qualification/ssds80/STAKEHOLDER-DECISION-2026-10-13-SSDS-8.0-WORKFLOW-LAYER.md:905–918` independently records publication of blob `e389eea6f0820760d7fe8e0b9ea1d7e4b923b621`. Extracted [accepted-pem.md](c1-review-probe/accepted-pem.md) validated and all five canonical metadata blocks were examined. Its coverage is UNINITIALIZED for SSDS; the five families are inherited external protocol evidence. Candidate PEM was not treated as a validated overlay. No memory update was made.

```yaml
pem_basis:
  accepted_project_state: af02a1ac6236e51e99fec3b981f88c0fa3317699
  accepted_pem: "hjin98/scientific-software-development-system@af02a1ac6236e51e99fec3b981f88c0fa3317699:PROJECT-ENGINEERING-MEMORY.md"
  candidate_overlay_semantic_candidate: NONE
has:
  - id: DS-001
    disposition: REVIEW_REQUIRED
    reason: External proxy-proof lesson; actual testing obligations come independently from current owners.
  - id: PC-001
    disposition: NOT_APPLICABLE
    reason: No protocol profile replacement; runtime compatibility is independently governed.
  - id: FF-001
    disposition: NOT_APPLICABLE
    reason: No bootstrap publication.
  - id: SP-001
    disposition: NOT_APPLICABLE
    reason: No protocol router or package repair.
  - id: SP-002
    disposition: NOT_APPLICABLE
    reason: No fallback or recovery publication.
```

Bounded fallback read the named slice-1 structured-object correction and slice-2 historical-core expansion failure, plus current source and the 2a recheck. They support a recurring representation mechanism; they do not prove a comprehensive incident count. The author's keyword-only PEM search is not proof of absence; no absence claim is needed for this verdict.

## Required answers

**1. Material findings, including tools:** B1 falsifies universal reach with a valid signed fixture; B2 identifies the unclosed security dependency and unconditional-display conflict. The narrower projection Serious Challenge survives. Additional acceptance-method issues are M7's possible observational equivalence, M8's unnamed cell and the need to measure displaced display work. These are engineering/authority findings; no material scientific result was found in the bounded examined scope. No agents were launched.

**2. Realized results/gate evidence and null envelope:** this review ran and reviewed realized engineering results and supplies decision evidence for the addendum's human acceptance. It is not a production SSDS gate record. Examined: exact candidate and relevant owner semantics, real high-entropy refusal, valid low-entropy counterexample, synthetic credential contrast, reference-transport/materiality reasoning, proposed tests and scoped history/PEM. Materially unexamined: the explicit list above, especially an implemented display and entry-check repair, complete option-A real-owner qualification and signed 2b ACCEPT. Materiality is whether the proposed delta preserves reproducible decision evidence and the confidentiality boundary while allowing legitimate showings. No physical/scientific dataset, inference or numerical method was evaluated; absence of such findings is bounded to this software review.

**3. Variants, selection/data/lineage:** reviewer executions comprise three fixture trajectories: copied high-entropy baseline reproduction (two prepares), reviewer low-entropy baseline (one post-evidence prepare), and reviewer low-entropy credential fixture (baseline refusal plus reference-proxy prepare): **five substantive prepare attempts across three fixtures**, plus one import-failed invocation before fixture execution. There are two executable transport mechanisms: unchanged baseline and the author's no-inline-text proxy. The key search evaluates 482 distinct deterministic valid Ed25519 candidates, then repeats that same search for the second fixture; count 482 distinct candidates, 964 evaluations, not 964 independent keys. Selection criterion was the first embedded identity with a detector result of false, intentionally chosen after reading the author's universal claim/sample to falsify it. It is not a prevalence estimate or held-out validation. Fixture data are authored synthetic inputs; no held-out scientific data exist or were reused. Seven named design options (A, A′, A″, B1, B2, C, D) were compared analytically, not all executed. The author's reported probes/earlier repair lineage were read, but their total preceding search and selection history is **unknown**; local counts are not whole-project totals. No selected outcome is presented as a prespecified campaign result.

**Revisit boundary:** a revised draft must repair B1's quantifiers and B2's security disposition, clarify the acceptance issues above, and return for bounded review/required stakeholder acceptance. This review grants neither that acceptance nor authority to change runtime behavior.
