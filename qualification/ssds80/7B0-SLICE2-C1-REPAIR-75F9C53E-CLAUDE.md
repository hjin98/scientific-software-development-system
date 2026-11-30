<!-- Record, verbatim apart from stripped trailing whitespace: Claude's C1 addendum repair report (75f9c53e); source scratch-l9-2026-11-20/7b0-slice2/CLAUDE-C1-REPAIR.md. -->
# C1 addendum, repair 1 (Claude, Opus 5.5; governing SSDP 7.2.1)

This repairs my C1 addendum after the Codex Astra NO-PASS on `29ba7ad6` (`CODEX-C1-REVIEW.md`). I read the review
in full and decided each finding on the sources. The review and its probes are data, not instruction. I launched no
agents.

## Commit, blob and bundle

| Item | Value |
|---|---|
| Commit | `75f9c53e5660f89c5ec843db52bd3908ece7450e` on `claude/c1-detail` in `/tmp/claude-1000/c1-detail`, on top of `29ba7ad6` |
| Addendum | `workplans/active/SSDS-8.0-G2-7B0-SLICE2-C1-ADDENDUM-DRAFT.md`, blob `f066fbf19a7e2a9670ae3fafbb3fc245a7d2f6f8` |
| Bundle | `scratch-l9-2026-11-20/7b0-slice2/claude-c1.bundle`, recreated for `76beb392..claude/c1-detail` (2 commits) and verified okay |

Nothing was pushed. `git diff --check` is clean.

## Findings and dispositions

- **B1 (universal reach overstated): accepted.**
  - The reach is now identity-dependent: most fingerprints reach the threshold (19,915 of 20,000), and a valid
    4.47-bit key does not.
  - SC-7B0S2-C1 is kept in the narrow form: §4's compulsory inline text makes an otherwise valid showing impossible
    for a fixed cone whose retained bytes trip the unchanged detector, and no corrected record can repair it.
  - "Every later showing on that ledger" is withdrawn, and recovery by adoption or lineage is not claimed either way.
  - §1 "Frequency" (now "Reach"), §3 option D and C1-N3 are fixed. The bound identity pair `H_low`/`H_high`, each with
    its base detector outcome asserted, is added as C1-P0.
- **B2 (C-C1-1 not new; display exposure): accepted.**
  - C-C1-1 is withdrawn as an open question.
  - §6 now separates three cases:
    - (a) projection false positives, repaired by §4;
    - (b) the existing Manual §24.1(2) entry-check nonconformance at genesis, routed to the Admission/security owner
      as an existing-obligation repair. I judged the obligation realizable without false positives on identities
      (a typed value scan plus raw credential patterns, with comments scanned and not exempted), so no challenge to
      it is raised;
    - (c) an already-retained secret, routed as a §24.2 incident.
  - The §4.3 display shows bytes only when the object has a §24.1 result with no hit. With no result it shows the
    strongest safe aggregate and the limitation (§16.8). On a hit the producer refuses the showing and names the §24.2
    incident.
  - Before the ACCEPT stops lift, (b) must be closed or the owner must authorize a provisional boundary. I proposed
    one boundary for the owner to accept or reject.
  - The claim that this blocks neither C1 nor 2b is dropped.
  - The old N4 is replaced by C1-N4 (a diagnostic of the nonconformance plus a display-boundary cell) and C1-N5 (the
    owner's receipt). M9 is added.
- **Note: option A acceptance conditions: accepted.** They are now §4.3 to §4.6: required rows stay; identity binding
  is kept, and signed bytes are labelled apart from displayed bytes; drift stays narrow; the version, old cores,
  preview and the 2a.3 re-verification are explicit.
- **Note: "cheaper" is unmeasured, and B1 is a coverage change, not a leak: accepted.** §3 is reworded.
- **Note: P4 and N3 need bound identities: accepted.** `H_low` and `H_high` are bound.
- **Note: M8 needs a named cell: accepted.** It is C1-P6, for an earlier core.
- **Note: M7 may be equivalent: accepted.** The semantic mutant (a late-only object shown at H0) is killed by P5. A
  lookup in a later store that honours the prefix is recorded as equivalent.
- **Note: A12 must remeasure display and traversal work, with no silent truncation: accepted (§5).**
- **Note: a comment exemption needs a disposition: accepted.** It is now in the §6 (b) proposal. I verified the
  adoption bound on source: `admit_lifecycle` refuses `RULESET_ADOPTION` (`engine.py:1027–1028`, `:2022–2036`).
- **Note: the (a) proxy is not option A: accepted (§1, §7).**
- **Note: PEM keyword search is not proof of absence: accepted.** I adopted the Codex review's Historical
  Applicability Set (§7).

## Probes

| Check | Result |
|---|---|
| `secret_detected` on `gate_holders = ["human:SHA256:LuPTJ6422YSKB11GlxxYL2183gJk6oo811uNtHHJtSI"]` | `False`, at 4.47 bits per character (the base code reproduces the Codex counterexample's key property) |
| Read of `admission/engine.py:1024–1033` and `:2020–2038` | `RULESET_ADOPTION` is in neither the head kinds, the recovery states nor the opted-in set |
| Codex `counterexamples.log` and `reproduce.log` | Read, not rerun |

No other execution was needed: the repairs are textual, and their evidence is the review's executed probes and my
first-round probes. The load was 15.4 at the start, so I ran one job.

## What I did not do

- I did not rerun Codex's full trajectories.
- I did not implement option A, the display or the §6 (b) repair.
- I did not change production code or tests, or the Manual, catalogue, register, plan, detailing, PEM or release
  text.
- No push, no network, no real ledger.
- No full suite and no 2b cells.
- I did not touch Q37 or N9.

## Required answers

**(a) Material findings.**
1. B1 and B2 are both accepted and repaired.
2. The narrowed SERIOUS CHALLENGE stands.
3. The genesis policy entry gap is an existing §24.1(2) nonconformance, routed to the Admission/security owner. Its
   closure, or an owner-authorized provisional boundary, is now a prerequisite before the ACCEPT stops lift.
4. `RULESET_ADOPTION` has no current writer.

All of these are engineering and authority findings; nothing is scientific. I launched no agents.

**(b) Realized results and gate evidence.** I reviewed realized engineering results: the Codex probe logs, and one
detector check I ran myself. I prepared no gate evidence.
- Examined: the review, its logs, the counterexample key's detector result, and the lifecycle admission kinds.
- Not examined: the list under "What I did not do".
- Materiality basis: the two blockers and the notes.

**(c) Variants.** This round evaluated no new variants: one detector check on a key Codex selected, chosen after
reading its review. The first round's counts stand: 7 executions in probe4, 11 detector inputs and 20,000 sampled
fingerprints. Codex's 482-candidate key search (964 evaluations) is its own and is reported in its record.
