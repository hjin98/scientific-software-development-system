<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A21-RECHECK-CLAUDE.md (trailing whitespace stripped). -->
# A21 revisions 1 and 2 — same-family recheck (Claude)

## Verdict: **NO-PASS**, on one blocker (RB1) with a one-clause repair. No SERIOUS CHALLENGE.

- **Candidate:** `e1756710` (rev 2), over `453e5290` (rev 1) and `c1757083` (rev 0), on `619508e4` (record item 159,
  SD-306).
- **Governing protocol:** SSDP 7.2.1.
- **Checker:** Claude (Opus 5.5), Claude-family AI. I also performed the first check, so this recheck is not
  independent of it.
- **Read as data.** Nothing was committed or pushed, and `~/.ssds` was not touched. Probes exist only in the clone
  `$TMPDIR/a21-check`.

**The blocker.** Leg 2's term (3)(a) is looser than A11 after a loss boundary. That contradicts the premise SD-306
chose (B) on, "never more permissive than A11", and SD-297 Q3's loss restriction. The defect came from my own first
check: my B-L2-1 text defined "stands" without the loss-boundary condition, and revision 1 carried it into (B).

## 1. Blocker

**RB1 — term (3)'s "standing" omits the loss-boundary hold (C §5.5 A21 term (3)(a), and (b); M §19.5 edit; S-46
row).**
- **The text.** Term (3)(a) says a status record "stands until its own author supersedes it or an upheld challenge
  disposes of it".
- **What the owners do.** §19.3's status, as its accepted owner derives it, also drops a record that does not hold
  across a loss boundary:
  - `reconstruction.py` skips `not state.cont(rid)`;
  - L8j tests `test_loss_withholds_a_low_proposal_and_cannot_revive_revocation` (status `OPAQUE` after `recovery()`)
    and `test_lost_or_revoked_replacement_...` pin this;
  - M §5.3/§5.4 give the general rule: support-tier judgments have no permissive effect after a loss boundary unless
    `cont`.
- **Probe P5.**
  - Setup: D3 `arch`, minimum `RECONSTRUCTED`; an exact-triple `RECONSTRUCTED` record by a counting human; then
    `recovery()`.
  - Result: the record is unsuperseded, its `status1` is `CLEAR` (not revoked), `cont` is `False`, `ACC = []`, and
    `reconstruction_status` is `OPAQUE`.
  - Consequence: under the drafted words, (a)-(d) all hold, so leg 2 gives `P`, while A11's status is below the
    minimum.
- **Authority.** SD-306 decides "standing counting" records. The catalogue's own `standing` (§4.1, `base`) includes
  `cont`, and SD-297 Q3 requires loss restrictions to be preserved. So this is a draft defect against decided
  authority, not a challenge to that authority.
- **Minimal repair.**
  - In (a), add "and holds across every loss boundary (`cont`, §5.3), as §19.3's status reads it".
  - In (b), either the same, or state that withheld lower records still count. Counting them fails closed and keeps
    the containment.
  - Add row R16 (pre-loss exact record, no attestation → `F`; attested → `P`) and a mutant "M-cont: drop `cont` from
    (a)", killed by that cell.

## 2. Question by question

### (1) B1-B3 and N1-N5: closed as I meant them

| Item | Closed by |
|---|---|
| B1 | "no member of `ACC(s)` acts" (`acts` is S0), with rows L13 and L14 |
| B2 | term (2)'s acting, unsuperseded adverse consultation, with X5 and X6 |
| B3 | the Manual keys on `ACC(s)` and on "where A21 is in force" |
| N1 | R-1 now rests on the option text and Q3 only |
| N2 | the constants paragraph names `bind(j)` |
| N3 | §0 cites C §4.3 |
| N4 | the rollback-versus-loss paragraph |
| N5 | P1b, R7 and C2-7 |

Residual note on B2 (RN1):
- Only an adverse consultation can supersede a consultation (`authorize._supersession_authorized` l.376-377). So:
  - X6's "since-superseded adverse consultations" implies a later acting adverse one, which itself blocks. That case
    is effectively empty.
  - An adverse consultation followed by an `ACCEPTED` re-consultation of the same triple, with no import yet, stays
    `F` under term (2), even though the latest consultation accepts.
- This fails closed (an import gives `T`). It should be listed (X8) so the owner sees that term (2) reads any acting
  adverse consultation, not the latest one.

### (2) Leg 2 against SD-306

- **S0/S1 only: yes.** Every term (3) input is a constant of the solve, and the static graph gains no edge, so §5.6
  holds:
  - (a): records, counting, scope;
  - (b): `base(q)`, which needs `cont` per RB1;
  - (c): `ACCEPTANCE` positions and `bind`;
  - (d): `stands⁻`, part of the veto.
- **(b) contains §19.3's applying set: yes.**
  - `current(q) = T` implies `base(q) > F`, so §19.3's paths are a subset of (b)'s paths, with the same per-unit,
    scope and endpoint conditions.
  - The (b) wording `base > F` (excluding superseded, revoked or blocked, non-continuous, `tgt`-failing and
    non-independent hops) is exactly option (B) as accepted. Revision 1 §0 said "acting, unvetoed (`base > F`)".
  - SD-306's summary drops that parenthesis. Both readings contain A11's set, and the draft follows the chosen text.
    Note RN2: cite revision 1's parenthesis in §1 so the summary is not read as the looser-edged, stricter "acting
    and unvetoed only".
- **Never looser than A11: no, until RB1 is repaired.** After the repair, (a)+(b) imply that §19.3's status is at least
  the minimum.
- **The tenure clause keeps A13's `F`: yes, via `bind`.** P3, rerun now, shows the carrier's acceptance at position 8,
  the tenure starting at 10, `binds_tenure` true, and `acts(j)` true.
- **Fence fixture off-route (P4): confirmed.** The same rerun prints `ssds-rules/4` with schema 1 and `a19` false. So
  `test_phase_g_7biv_fence` cannot carry leg 2, and the new schema-2 `/4` fence cell C2-8 is genuinely owed.
- **Manual and catalogue texts.**
  - C §19.3 and C §19.5 are fine.
  - The M §19.3 sentence is fine.
  - Note RN3: the M §19.5 summary ("three marks") omits (d) and the binding half of "in its tenure". Add "no standing
    adverse acceptance or gate rejection there" and "admitted in or bound to its tenure".

### (3) Kinds and mode partition

- **Disjoint and complete: yes.** Kind `EXTERNAL` takes term (2) in any mode but `UNCLASSIFIED`. Other kinds take
  term (1) in `LEGACY(p)` and term (3) in `NATIVE` or `UNGOVERNED`. Mode `UNCLASSIFIED` and kind `UNCLASSIFIED` take
  none.
- **No subject has two fallbacks,** and X7's overlap is fixed.
- **No subject that should have a fallback lacks one.** Term (3) excludes domains without a minimum. Under
  `RECONSTRUCTION_MINIMUM` defaults that is every domain outside D1-D4, unless policy sets a key. System units
  (`MANIFEST`, `POLICY`) carry no counting status (`_subject_scope`), so (a) fails there, consistently.
- **Note RN4: "exactly one of these terms holds".** Since the terms are disjoint this equals "one holds". As written,
  though, an overlap introduced by a later edit would turn `prov` off silently. Write "one of these terms holds (they
  are disjoint, §3)", and keep C2-13 as the guard.
- **Note RN5: X7 is unverified.** I did not verify that an `EXTERNAL` unit can be in `LEGACY(p)` mode at genesis on
  `/4` (GR29 refuses transitions into it). If it cannot, X7 and M-overlap's cell are unbuildable, and the exclusion is
  harmless but untestable. The build should say which.

### (4) R-5 and R-6

- **R-5 (leg 2 reads gates as empty; a gate `REJECT` blocks).**
  - *Faithfulness.* It is faithful to M/C §19.5 ("accepted only through its owner's acceptance (human-gated where
    policy requires); until then ... provisional"), and its premise holds: `Workflow.decidable_gates` gives
    `UNGOVERNED` subjects no gate.
  - *Authority.* SD-306 does not decide gates, so R-5 is a new reading the stakeholder must accept. The draft flags it
    (sub-question 2). Not a deviation from SD-306.
  - *Note RN6.* Required judgment kinds are equally undecidable for an `UNGOVERNED` subject, yet R-2 keeps them
    binding. If a domain's policy names required kinds, leg 2 is inert for its `UNGOVERNED` subjects for the same
    reason R-5 gives for gates. State this, or extend R-5.
  - *Note RN7.* (d) blocks only an adverse `ACCEPTANCE` and a gate `REJECT`. Other §5.10 adverse outcomes on the exact
    triple (a `REVIEW` `NO_PASS`, a `CONFORMANCE` `NONCONFORMANT`) do not block unless their kind is required. That
    matches ordinary validity, but SD-297 Q3 speaks of adverse restrictions generally; say why the set is limited.
- **R-6 (literal tenure clause).**
  - *Faithfulness.* Faithful to SD-306's words, and it fails closed, so it is not a blocker.
  - *Effect.* It brings into leg 2 exactly what B1 removed from legs 1 and 3: a frame `ACCEPTANCE` of a pending or
    abandoned enactment moves the admitted state, against M §5.2. Every candidate carrying a prospective acceptance of
    a reconstructed ancestor would switch its descendants from `P` to `F` in the admitted state until integration, and
    for the rest of the tenure if abandoned.
  - *The narrowing.* Passing acceptances would count where they act, and adverse ones in every state. It keeps A13's
    `F` (P3 rerun: `acts(j)` true) and R9.
  - *Authority.* It changes SD-306's words, so it is the stakeholder's decision. The draft correctly puts it as
    sub-question 4.
  - *My recommendation differs from the draft's:* I recommend the narrowing, for consistency with B1 and §5.2, rather
    than keeping the literal text.
  - *Related (R15).* Admitting a passing acceptance before its gate lowers `P` to `F` until the gate. This follows
    from SD-306's (c), and §19.5's new "otherwise not valid" covers it. The stakeholder should see it as decided
    behaviour.

### (5) §5 rows and §6 mutants

- **M-tenure.** Killed by C2-8: with (c) dropped, the fenced returned triple has an exact counting record
  `RECONSTRUCTED` (P3), so `P`. Also killed by C2-9.
- **M-bound.** Killed by C2-8 alone, provided the schema-2 fixture reproduces P3's shape: an acceptance before `τ(s)`,
  bound, and no other `ACCEPTANCE` of `s` at or after `τ(s)`. The cell should assert that shape.
- **M-currency. Plausible only if C2-4 fixes the domain or threshold so that the bridged lower record is below the
  minimum (note RN8).**
  - P1a (my probe) used a D4 subject, minimum `PARTIAL`. With a `PARTIAL` lower record, (b) holds in both states, so
    the mutant survives.
  - C2-4 needs a D1-D3 subject, an explicit `RECONSTRUCTED` policy minimum, or an `OPAQUE` lower record.
  - P1's first run showed that a D2 governing subject needs a revision assessment to be valid.
  - C2-5 kills it independently, given the same threshold care.
- **M-overlap.** Killed by C2-13/X7 if X7 is buildable (RN5).
- **M-status, M-exact, M-flat, M-gates, M-reject, M-min, M-acting.** Plausible as stated. M-acting's cell depends on
  how sub-question 4 is settled.
- **Missing:** M-cont (RB1).
- **Leg 2 pins.** The leg 2 pins are static only, as the draft discloses; I did not mutate leg 2 either. Legs 1 and 3
  pins stand as I verified them in the first check.

## 3. What I ran

All runs used `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B` from `orchestrator/` with `PYTHONPATH=src`, one
process at a time.
- **P5:** `tests/ssds/test_probe_a21_recheck.py`, the loss-boundary premise for RB1. OK.
- **P3 rerun:** `tests/ssds/test_probe_a21_fence.py`, extended to print `a19`, system, schema and `acts(j)`. OK.
  - Output: `ssds-rules/4`, schema 1, `a19` false, `j` at position 8, `τ = 10`, bound, acting, status `RECONSTRUCTED`,
    `valid` `F`.
- **Static reading:**
  - draft revisions 1 and 2, and revision 1's §0 (B);
  - stakeholder record item 159 (SD-306, SD-307);
  - `reconstruction.py` (`cont` and revoked skips);
  - `authorize.py` (consultation supersession, `ADVERSE_CONSULTATION`);
  - `workflow.py` (`decidable_gates`, `NO_ACCEPT_KINDS`);
  - `state.py` (`reconstruction_minimum`);
  - the L8j revision tests on loss.

## 4. Not examined

- No mutant of any leg was run in this recheck. Leg 2 has never been mutated.
- I did not verify the buildability of X7 (`EXTERNAL` in `LEGACY(p)` at genesis on `/4`) or the `/4` admissibility of
  frame imports.
- Whether any policy in use sets gates or required kinds for `UNGOVERNED` domains.
- §5.10's full reach for adverse `REVIEW`/`CONFORMANCE` of a subject triple.
- Brief and gate-core rendering of an A21 `P`; Dispatcher effects; PEM; §16.11.
- The A20 draft and SD-307.

## 5. Required answers

(1) **Material findings:**
- RB1: term (3)(a) is looser than A11 after a loss boundary (P5). Repair: add `cont`, plus R16 and M-cont.
- B1-B3 and N1-N5 are closed.
- Leg 2 is otherwise S0/S1 and contains A11's applying set.
- The tenure clause keeps A13's `F` via `bind`, and the fence fixture is off the A21 route (`/4` schema 1), so the new
  C2-8 is right.
- R-5 and R-6 are new readings for the stakeholder. I recommend the R-6 narrowing.
- Notes RN1-RN8.
- No agents were launched.

(2) **Realized results or gate evidence:** none. This was a D3 design-text recheck; P5 and P3 are design evidence on
test fixtures. Null envelope: §3 lists what I examined and §4 what I did not.

(3) **More than one variant:** probes only.
- P5 is new, and passed on its first run.
- P3 was rerun once, with added printouts. It is the same fixture and state as in the first check.

No variant selection affects a conclusion, and no held-out data was involved. Lineage: this extends my first check
(`A21-CHECK-CLAUDE.md`), whose own wording introduced RB1's omission.

## Revision 3 recheck (`622e0b42`; delta from `e1756710` only)

### Verdict: **PASS**. No blocker and no SERIOUS CHALLENGE. RB1 and RN1-RN8 are closed as I meant them; two minor notes below.

### RB1

- **The catalogue term.**
  - (a) now requires the exact-triple record to be at least `min(s)` and to hold across every loss boundary (`cont`,
    §5.3).
  - (b) counts standing counting bridged records whether withheld or not.
  - The Manual §19.5 summary ("holding across every loss boundary"; "no lower such record bridged ..., withheld or
    not"), S-46 ("exact-triple record must hold ... (`cont`), while withheld lower bridged records still count") and
    §6's helper ("`cont` applies to (a) only") say the same.
- **Never looser than A11: yes.** §19.3's applying set holds only records that are counting, standing, `cont`, and
  exact or bridged through current hops. That is a subset of (b)'s set, since `current(q) = T` implies
  `base(q) > F`, and (b) drops no `cont` filter that §19.3 applies. (a)'s record is in §19.3's set (a record applies to
  the triple it names, M §19.3), so that set is non-empty. Hence (a) and (b) imply that §19.3's status is at least
  `min(s)`.
- **P5 under the repaired wording (by reasoning).** The pre-loss exact `RECONSTRUCTED` record has `cont = False`, so
  (a) fails and the result is `F`, which agrees with §19.3's `OPAQUE`. That is R16 as drafted.
- **Overreach beyond R5 and R17: none found.**
  - (b)'s only extra members over §19.3 are (i) records bridged by acting but non-current hops (R5) and (ii) withheld
    lower records (R17).
  - A hop that itself fails `cont` has `base = F`. So it neither bridges nor loosens anything.
- **R16, R17, C2-15, M-cont and M-withheld are plausible as stated.**
  - M-cont lets a withheld exact record satisfy (a), giving `P` in R16, so it dies.
  - M-withheld drops R17's lower record, giving `P`, so it dies.

### Notes

- **RRN1 — RN4 residue.** "Exactly one" survives in the S-46 row ("exactly one of terms (1)-(3) holds") and §6's
  production bullet ("exactly one `prov` term holds"). Since the terms are disjoint, behaviour is the same. Align both
  with the catalogue's "one ... (they are disjoint)" so the register and build texts do not encode a stricter test
  than the owner.
- **RRN2 — C2-15 arrangement.**
  - For R17's lower record to be bridged at all, either it must name the exact current triple (another author's
    pre-loss record), or its hops must themselves be post-loss or attested. A pre-loss hop is withheld (`base = F`),
    so it does not bridge, and R17 would then not arise.
  - (a)'s higher record must be post-loss or attested.
  - As in RN8, the lower record must be below `min(s)`.
  - The cell should assert all three, or M-withheld may survive by construction.

### Each RN fix

- **RN1:** closed. X6 is rewritten, and X8 is added (adverse then `ACCEPTED`, no import: `F`, an import gives `T`),
  with term (2) stated to read any acting adverse consultation, not the latest. This is correct against
  `authorize._supersession_authorized`.
- **RN2:** closed. §1 now cites revision 1's `base > F` parenthesis.
- **RN3:** closed. The summary has four marks, including (d) and "admitted in, or bound to".
- **RN4:** closed in the catalogue term; residue noted as RRN1.
- **RN5:** closed. X7 is flagged, with M-overlap conditional on it.
- **RN6:** closed. R-5 states that required kinds stay binding, and R-5b is offered as sub-question 2b with both
  effects stated.
- **RN7:** closed. §3's explanation is correct: (d) restores the two adverse facts that `j₀` stands in for, and every
  other adverse judgment keeps its ordinary-validity reach.
- **RN8:** closed. C2-4 fixes a threshold that kills M-currency. C2-8 asserts P3's shape before asserting `F`.

### R-6 neutrality

Sub-question 4 sets out both readings with for and against. It correctly notes that both keep A13's `F`, R9 and
§5.6. Each recommendation is attributed rather than presented as the default. This is neutral enough for the
stakeholder.

### What I ran

Nothing executed. I read `git diff e1756710..622e0b42` and checked residual wording by grep. The P5 premise was
reapplied by reasoning, using P5's recorded output from the recheck. The probes remain in the clone only.

### Required answers

1. **Material findings:** revision 3 PASSes; RB1 is closed and the result is never looser than A11; notes RRN1 (stray
   "exactly one" in S-46 and §6) and RRN2 (C2-15 arrangement). No agents were launched.
2. **Realized results or gate evidence:** none. This was a design-text delta review. Null envelope: the delta and the
   residual-wording grep were examined. Not examined: anything outside the delta, X7's buildability, and required-kind
   policies.
3. **More than one variant:** none in this pass. Lineage: this is the third pass after `A21-CHECK-CLAUDE.md` and the
   recheck above.
