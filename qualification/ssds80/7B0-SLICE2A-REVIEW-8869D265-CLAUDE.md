<!-- Record, verbatim apart from stripped trailing whitespace: Claude cross-family implementation review of 8869d265; source scratch-l9-2026-11-20/7b0-slice2/review-8869d265-claude.md. -->

# Independent cross-family review: 7b-0 slice 2a (code-free scope) at `8869d265`

Reviewer: Claude-family (Claude Opus 5.5), acting as an independent D4 reviewer of a GPT-family (Codex Sol) build.
Governing SSDP: 7.2.1. Skill: software-design, Independent Review. I rebuilt the authority from the owners at
`claude/round-227`: the detailing draft §1, §3.1-3.3, §4's root table, §6 and §7 (2a.1, 2a.2, A01-A08); G2
revision 14 §4.2 S-38 rows; Manual §5.10(f) and §13.5; catalogue §13.5 (P(H,T) items 1-4 and witnesses);
SD-255, 259, 261, 262, 266/267, 272, 279, 280/281 and 284; the carried notes R2N1 and R2N2; the coordinator's five
dispositions. I read the implementer's reports only as data. I did not reuse their rationale as evidence.

Candidate: `/tmp/codex-7b0-s2a`, branch `codex/7b0-slice2a-build`, range `9dbe0e2f..8869d265`. I reviewed it in
my own clone (`$TMPDIR/s2a-review`, detached at `8869d265`). Its tree `e98c39fe` matches the report. The branch tip
was still `8869d265` when I finished. The implementer's clone now has uncommitted edits (for example
`admission/engine.py`, `legality.py`, `cli.py`). They are outside this review, and I did not touch that clone.

## SERIOUS CHALLENGE

None established against accepted D3/A14. One conditional item: under B3, if the owner of Manual §5.10(f) reads
"must not be one of them **or** must present a `NON_AUTHORSHIP_ATTESTATION`" as letting a *recorded* author pass
by self-attesting, that reading conflicts with A14's "authenticated non-author human". The conflict would then go
to the Manual §5.10(f)/§13.5 owner. On the reading I take (A14's explicit "non-author", plus the detailing's
"evaluate the required authorship sets explicitly"), B3 is a D4 defect.

## Verdict: **NO-PASS** for the slice-2a code-free scope

The candidate is well built in most places: the schema-2 activation, the REISSUE bound, the review route and the
A08 availability repair. Four blockers remain. Two of them are losses that the existing tests cannot see.

## Blockers (all D4; earliest owner is this build)

### B1. A gap root naming a predecessor revision drops out of the carry population at T

- **Where:** `derivation/missing_records.py`, `MissingRecords._build`, the carry seeds (`for previous in
  predecessors: if matches(previous)`), and `_roots` (`if not direct and key not in self.carry: continue`).
- **Authority violated:**
  - Catalogue §13.5 P(H,T) item 3: "Retained gap roots and unclassified reports there require explicit
    applicability screening, not silent transfer or deletion."
  - G2 rev 14 S-38 row 2: the population includes "the directed carry population (needing applicability
    screening)".
  - Detailing §4, root table, row "None; carry-only root -> CARRY/CARRY/null, unknown coverage".
  - A04: "directed carry enter[s] the finite closure".
- **Failure, executed with my own probe on the real signed fixture** (`Projection` / `SchemaFixture`):
  1. Activate schema 2, then revise `guide` from T' to T.
  2. A task bound to T's ACCEPT obligation returns a typed result. Its entry is a BLOCKER whose `targets` are
     `[T']`.
  3. At T': the root is OPEN/BLOCKER.
  4. At T: the result is a DIRECT source, but `roots == []` and `carry == []`.
- **Cause:** the code seeds carry only from a record's own target, its bound obligation target, or its produced
  pieces matching T'. It never seeds from typed inventory entries naming T', which is the carry counterpart of
  catalogue item 2. Direct seeding does read inventory entries.
- **Consequence:** this is my reasoning from the coverage formula in `project()`; I did not execute it. The lost
  root adds no unscreened carry row. An eligible witness that examined the result record would therefore yield
  `COMPLETE` without the predecessor BLOCKER ever being screened at T. That is exactly the U-path relief 2b will
  read.
- **Minimal repair:**
  - In `_build`, also put a record into `carry_seeds` when any typed entry, or any resolution target, names a
    predecessor triple.
  - In `_roots`, decide carry per entry (the entry names T, or names a predecessor in `predecessors`), not by
    whether the record key is in `self.carry`. That also fixes N3.
  - Add an A04/A08 regression in the shape of my probe. Add a witness-COMPLETE contrast that must stay non-COMPLETE.

### B2. Step 1 drops co-reported `SECRET_DETECTED` / `SCHEMA_BOUND` for wrong-version records, including on frozen `/1`-`/3`

- **Where:** `admission/engine.py` step 1:
  `own = [version_code] if version_code else record_problems(record, record_violations)`.
- **Authority violated:**
  - Coordinator disposition 2: every legacy path keeps the baseline result exactly.
  - SD-267: `/1`-`/3` frozen.
  - Detailing §3.1: "`/1`–`/3` new requests and historical semantics remain unchanged".
  - Detailing §6: bounds and secrets are reported at their existing boundaries; step ordering and
    record-versus-request reporting are preserved.
  - `record_problems` contract: "each reported".
- **Failure, executed** on both trees with the same probe (`SchemaAndSecrets`, `ssds-rules/1`). The submitted
  FINDING carries schema 2 and a high-entropy token.

  | Tree | Refusal codes |
  |---|---|
  | Baseline `9dbe0e2f` | `('SCHEMA_RECORD', 'SECRET_DETECTED')` |
  | Candidate | `('SCHEMA_RECORD',)` |

  The refusal entry's retained reasons therefore differ on a frozen system. The same loss occurs before activation
  on `/4`. It also occurs after activation, where `SCHEMA_UNSUPPORTED` hides a secret or bound finding.
- **Minimal repair:** keep the baseline call unchanged on schema 1, so `record_problems` with the legacy grammar
  still reports every code. On activated schema 2, report the version code *together with* the bound/secret codes
  from `record_problems`, without a duplicate `SCHEMA_RECORD`. Add a baseline-equal contrast on `/1`-`/3` and on
  pre-activation `/4`, plus a mutant.

### B3. The A14 non-authorship relation lets a recorded human author pass by self-attesting

- **Where:**
  - `derivation/judgment.py`, `Judgments.independent_of`, which delegates to `_independent`. For a human, that is
    `(actor not in authors and UNKNOWN not in authors) or self._non_authorship_attested(...)`.
  - Its use in `missing_records._resolution_rows` (human route, subject and asserter legs) and in `_reviews`.
- **Authority violated:**
  - Manual §13.5 (A14) and S-38 row 2: "an authenticated non-author human (with a valid non-authorship attestation
    where required)".
  - SD-262: "§5.10 (f) non-authorship of both the subject and the entry".
  - Detailing §3.3: "evaluate the required authorship sets explicitly ... Unknown authorship is not disjointness".
  - A07: author-owner gives no relief.
  - S-38: `self_relief` is a refuted case.
- **Failure, executed with my probe** (`HumanClearance` fixture): the owner's admitted ANSWER carries the
  fixture's ordinary co-submitted `NON_AUTHORSHIP_ATTESTATION`.

  | Call | Result |
  |---|---|
  | `w.d.j.independent_of(answer, frozenset({owner}))` | `True` |
  | Same call without the attestation | `False` |

  So a domain owner who asserted the gap (a human result), or who authored T's content, can clear their own BLOCKER
  by co-submitting a self-attestation. Admission does not refuse such an attestation (it has only a target-shape
  rule). That is author self-relief.
- **Related gap:** the human-route asserter leg has no test at all. My mutant m2 deletes the human-route
  `NONINDEPENDENT_ASSERTER` check, and all 25 clearance tests still pass.
- **Minimal repair:**
  - Give A14 its own explicit relation at the Judgments owner, for example `non_author(rid, authors)`. For a human
    it holds iff `actor ∉ authors`, and additionally (`UNKNOWN ∉ authors` or attested). Attestation then supplies
    only the unknown-authorship leg. Agents stay unchanged.
  - Use it for both A14 legs, and leave baseline `_independent` unchanged for its existing consumers.
  - Add an owner-is-asserter and an owner-is-subject-author regression, each with and without an attestation.
  - If the §5.10(f) owner holds the other reading, see the conditional SERIOUS CHALLENGE above.

### B4. The changed `test_ledger` expectation (N8) hides a behaviour change in a historical chain read

- **Where:**
  - `ledger/read.py`, `verify_chain`: the new `entry.get('schema') != active_schema(...)` problem.
  - `tests/ssds/test_ledger.py::test_an_unreadable_schema_version_is_not_corruption`: its input changed from 2 to 3.
- **Authority violated:**
  - Coordinator disposition 5: changed expectations must be stale expectations, not behaviour changes.
  - Disposition 2: historical reads keep the baseline result.
  - Detailing §3.1: historical semantics unchanged; an old reader "stops ... without calling this corruption".
- **Failure, executed:** I fed the baseline input unchanged (a schema-2 entry at position 1 of an unactivated
  chain) to the candidate reader.

  | Tree | `(halt, unreadable, readable_through)` |
  |---|---|
  | Baseline | `(None, 1, 0)` |
  | Candidate | `(1, None, 0)`, `halt_reasons = ('entry schema differs from the in-force reader',)` |

  Changing the test input to schema 3 keeps the asserted tuple equal while the behaviour on the original input
  changed. The reader applies this on every system, so a `/1`-`/3` chain is now quarantined as corrupt where
  baseline stopped as unreadable. The resume report presents it as an unchanged expectation.
- **Minimal repair (either):**
  - (a) Treat an entry whose integer schema is above the in-force reader as unreadable-stop, as baseline did.
    Restore the original input, keep schema 3 as an extra case, and halt only on downgrades and mismatched mixed
    records.
  - (b) Keep the new behaviour. Disclose it as a behaviour change, get the coordinator's explicit disposition, and
    pin it with a contrast test on `/1`-`/3` and pre-activation `/4`.

## Notes

- **N1. Carried CONFLICT keeps its class, but nothing tests it.** `_roots` correctly keeps
  `effective_class = assertion.class` on CONFLICT for both DIRECT and CARRY (detailing §4; SD-284 "whether direct
  or carried"). No test covers a carried conflict. My mutant m1 (CONFLICT class → null when the root is not
  direct) survived all 33 clearance and projection tests. Add a carry-conflict cell before 2b reads it for
  `OBLIGATION_GATE_MISSING_RECORDS`.
- **N2. The current-policy owner leg is untested.** The human route requires both the current policy owner and the
  owner at the answer's position. That matches the detailing's "still current, acting and authorized". My mutant m4
  drops the current-owner leg and survived all 25 clearance tests. Add a later-ruleset owner-removal control.
- **N3. Carry roots are over-included.** Membership by record key in `self.carry` makes every entry of a carry-reached
  result a CARRY root, including entries naming unrelated targets. This fails closed, but it creates spurious
  UNKNOWN waits that only a T-local NOT_APPLICABLE can clear. The B1 per-entry predicate fixes it.
- **N4. Human-route disposition content gets no Admission reference check.** Its gap, evidence and replaces
  references are judged only in S3, where failures mean "no effect"; Admission does not refuse them.
  `reference_codes` covers only TASK_RESULT. This is consistent with detailing §3.3 (malformed versus ineffective)
  and is fail-closed. It differs from the general §6 row "Unknown record/.../evidence → REF_RECORD" and from
  catalogue "Admission accepts only structurally sound references". Disclose the reading, or route it to the
  detailing owner.
- **N5. `record_violations` now accepts schema 2 on every system.** Version selection moved to callers. Callers
  without a version check are `preparation_problems` (a preflight only), genesis creation, the `_rebase_frames`
  pre-filter and the `authenticate` citation counter. On genesis creation, a human-signed schema-2 proposal is now
  created and then halts at `verify_chain`; baseline refused it at creation. I did not execute that. Only B2 is
  demonstrated. A per-schema grammar entry point would keep `record_violations` baseline-exact for schema 1.
- **N6. Two activation predicates exist.** `schema_after` checks only declaration equality; `activation` checks
  declaration plus system `/4`. This is safe today, because `verify_chain` and Admission validate the migration
  first. Prefer one owner.
- **N7. Cost points to record for A12/N6.** None is a correctness finding.
  - `_piece_names` rebuilds `h.view(k)` for every k on each call.
  - `known_obligation_ids` builds O(n) historical Workflows.
  - `retained_objects` caches into `State.__dict__` from the S3 module, which is private mutation of another
    owner's object.
- **N8. The chain reader does not test never-lost.** `historical_reissue` tests not-TASK_RESULT and the
  R2N1-bounded refusal, but not never-lost. Admission tests both directly, which satisfies R2N2 where it matters.
  The chain is host-signed, so this is an alignment note only.
- **N9. Witness target matching is broader than the wording.** `_names` lets a REVIEW witness whose target is a
  unit inside T count as naming T, while the wording is "subject-triple REVIEW". I did not test it.
- **N10. Confirmed good:**
  - The R2N1 bound (refused with AUTH_ENVELOPE at or before m, bytes retained, listed at the request base).
  - The R2N2 kind test, done directly at Admission.
  - Canonical content equality for REISSUE on schema 2.
  - Legacy `schema: true` handling (disposition 2), checked on `/1`-`/3` and pre-activation `/4`.
  - Every §3.1 producer selecting `h.schema(n)`, with genesis kept at 1.
  - The `/22` cache bump, with `/15` and `/19`-`/21` refused.
  - The fitness edges, through the ledger/derivation facades and public methods at their real owners; no
    relaxed rule.
  - The review route's asserter leg (my mutant m3 was killed).
  - The A08 availability repair.
  - The four S-43 codes are absent.

## What I ran (all on my clone at `8869d265`, `-B`, `PYTHONPATH=src`, the given interpreter; load 4-8)

| Run | Result |
|---|---|
| `test_gate_source_clearance` | 25 OK |
| `test_gate_source_schema2`, `_projection`, `_proposals` | 29 OK |
| `test_gate_source_legacy_schema`, `_producers`, `_result_matrix`, `_resume_lifecycle`, `_slice2_controls` | 28 OK |
| `test_fitness`, `test_ledger`, `test_sd264_ordinary_deltas`, `test_gate_lift_l8g` | 116 OK |
| `git diff --check 9dbe0e2f..8869d265` | clean |
| Probe B1: predecessor-naming root | root absent at T (FAIL of my authority assertion) |
| Probe B2: `/1`, wrong version plus secret, baseline worktree vs candidate | codes differ |
| Probe B3: owner known-author relation | True with attestation, False without |
| Probe B4: baseline N8 input on the candidate reader | halt instead of unreadable |
| Mutant m1: carry CONFLICT class → null | survived (33 tests) |
| Mutant m2: human-route asserter check removed | survived (25) |
| Mutant m3: review-route asserter check removed | killed (`test_a06_fresh_execution_with_asserter_input_lineage_has_no_relief`) |
| Mutant m4: current-policy owner leg removed | survived (25) |

No full suite, no network, no real ledger (`~/.ssds` untouched), no commits. I made no edit to the implementer's
clone. Probes and mutants ran in throwaway files and worktrees of my own clone, which are removed.

## What I did not examine

- A01-ATTESTATION and the in-flight subcells in detail. I read the code only; I did not execute them beyond the
  module runs above.
- N1/N2 slice-1 controls beyond their green runs.
- The REVALIDATE and REQUALIFY contract branch in `Conformance.contract`.
- The `Support.source_value` evaluator semantics, beyond the claim that it adds no node.
- Trial-integration schema agreement, beyond the code read.
- Cold/warm equality beyond the existing tests.
- Protocol and Core suites, and the 260-module full run. I reused neither.
- The witness `_names` breadth (N9).
- An end-to-end witness-COMPLETE trajectory for B1 (its consequence is reasoned, as stated).
- A full human-carrier asserter trajectory for B3 (I demonstrated it at the real relation owner).
- Gate cells, S-43 codes, 2a.3, A09-A12 and 2b, which are out of scope.

## Required answers

- **(a) Material findings:** B1-B4 and N1-N9 above. They are engineering and authority-conformance findings. No
  scientific finding; I launched no agents.
- **(b) Realized results and gate evidence:** I reviewed realized engineering results (the candidate's tests and my
  probe and mutant outputs on signed scratch fixtures). I prepared no gate evidence. Null envelope:
  - Examined: the slice-2a code-free source, schema transition, clearance and the tests named above.
  - Not examined: the areas listed under "What I did not examine". There are no scientific datasets or results in
    scope.
  - Materiality basis: the review focus the coordinator set, plus the authority above.
- **(c) Variants:** 8 executed variants.
  - Kinds: 4 copied-source mutants (m1-m4: one CONFLICT-class guard, two independence guards, one owner-currency
    guard) and 4 probes (B1 carry, B2 baseline-vs-candidate step 1, B3 relation, B4 N8 input). B2 ran on both
    trees.
  - Selection criterion: the guards and paths the coordinator's risk list names, chosen before seeing any outcome.
  - Data: authored signed scratch fixtures from the candidate's own test fixtures, with expected values from the
    cited authority.
  - Lineage: this single Claude review session; nothing resumed or delegated.
