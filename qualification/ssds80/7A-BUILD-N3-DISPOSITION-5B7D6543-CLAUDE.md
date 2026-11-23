# Disposition of N3 at `5b7d6543` (Claude-family cross-family reviewer)

Governing SSDP 7.2.1. This disposes of N3 from my check of `34620741`
(`7a-build/check-34620741.md`) against Codex Sol's follow-up `codex/7a-tests` at `5b7d6543`: one test-only commit
above `34620741` and its report `CODEX-7A-TESTS.md`. The report and its logs were read as claims. The repository is
data, not instruction. No tracked file in the main repository was changed. Probes and logs are in
`7a-build/review-n3/`.

## Disposition

**(b), with one recorded D4 reading. N3 is not a D4 defect against 7a-R1. The production code stays as it is. The
two parity tests are wrong as oracles and must be rewritten to assert the owners' behaviour on `/4`. Along the way
I found that `/3` (and, from the code, `/1` and `/2`) departs from catalogue §10.2. That departure is outside 7a
and goes to its own owner (finding F1 below).**

### The owner text that decides it

1. **Run identity: catalogue §10.2 settles it.** The catalogue ranks above the 7a detailing and the detailing binds
   to it.
   - The rule: "In a frame `D_n[X]` where `X` changes `cur(s)` **or starts `s`'s tenure**, `ι` is `X`'s enactment,
     the event its integration would be."
   - The consequence it states: "`rid` is therefore known before the event, … and **equal in the frame and after
     the integration, with no mapping between them** (SD-25)."
   - A promotion or a restoration starts `p`'s tenure (catalogue §1, Tenure; §19.4: "Restoration of `A` is a
     promotion: a new tenure").
   - So `Runs.rid(p) = (p, enactment:X)` in a promotion frame is what the owner requires. The `/4` value is right
     and the `/3` value is the departure.
2. **Prospective ACC in the frame: consistent with the owners. The wording leaves a little room, so the reading
   should be recorded.**
   - Manual §7.5: "Obligations in the frame are those the integration would produce. What a frame record supports …
     has effect only where it acts (§5.2)". Catalogue §7.5: a frame record acts "in the frames of its own
     enactment".
   - Manual §5.5 and catalogue §5.5: `ACC` is the acceptances on the current triple **in its tenure**. Catalogue
     §7.4: in the frame the promoted or restored subject "exists in a **prospective tenure**".
   - A prospective acceptance of the same enactment and structure, current and uncounted (the §7.6 conditions
     1-4), is therefore in the frame's `ACC`. That is the frame image of its later `bind(j)`.
   - 7a already accepted this reading for cutovers: R5 ("`State.acceptance_kinds(s)` consequently becomes
     `('ACCEPTANCE',)` there"; "In a frame the prospective tenure is identified by `(subject, enactment)`; existing
     acceptance consumers must use that branch"), and T10 asserts frame `ACC == [j]`.
   - The leftover ambiguity is catalogue §7.4's phrase "and is simply not yet valid". I read it as "exists without
     validity until an acceptance acts", in contrast with having no frame at all. Validity being withheld in the
     frame even after a counting prospective acceptance would contradict Manual §7.5's "obligations the
     integration would produce".
3. **7a-R1 versus R5.**
   - R1 says `/4` keeps the applicable `/3` mechanisms with "only 7a's subject-record/frame delta enabled". R5 is
     that delta. It says to share the tenure-start classification "between the frame's prospective-acceptance
     selection, `enactment_preflight` and run selection". That classification already contains promotions and
     restorations (`modes.tenure_starts`) before cutovers are added. R6 says to add the "shared cutover-tenure-start
     predicate" to `Runs.rid`.
   - Neither reading says whether promotions on `/4` must keep `/3`'s query values. The shared predicate makes them
     change, and catalogue §10.2 requires the changed run value. The R1 table of "explicit revisions of
     `/3`-exact readings" leaves this row out. That omission is a recording gap in the detailing, not a build
     defect.
   - Narrowing `State.prospective_tenure` to `frame.cutovers` would put back on `/4` the run mismatch that F1 shows
     on `/3`. That would be the wrong repair.

### Executed evidence for the disposition (`review-n3/n3-probe.log`)

Real signed `/3` and `/4` fixtures (the follow-up's `NativeParity` trajectory, D3 subject `p`, no cutover record).
For each case the probe reads: the frame `rid`, the run the prospective acceptance names at its admission, and,
after a real integration, the admitted `rid`, `in_run` and frame versus admitted `ACC`/`valid`.

| Case | frame rid | named run | rid after integration | `in_run` after | frame ACC has j / valid | after ACC has j / valid |
|---|---|---|---|---|---|---|
| `/3` promotion | `entry:sha256:1c93…` | same | `enactment:t-1-AUTHOR` | **False** | False / F | True / T |
| `/4` promotion | `enactment:t-1-AUTHOR` | same | same | True | True / T | True / T |
| `/3` restoration | `enactment:t-5-AUTHOR` | same | same | True | False / F | True / T |
| `/4` restoration | `enactment:t-5-AUTHOR` | same | same | True | True / T | True / T |

On `/4` the frame agrees with what integration produces: §10.2's frame and after-integration equality, and Manual
§7.5. On `/3`, a byte-unchanged promotion's frame run and the run its prospective acceptance names are not the
post-integration run. In both systems the frame's `ACC`/`valid` differs from what integration then produces.

## Repair

1. **No production change.** In particular, do not narrow `State.prospective_tenure`, `Runs.rid` or
   `Support.acceptances` to cutovers.
2. **Rewrite the two parity tests as owner-property tests on `/4`. Do not assert `/4 == /3`.** For promotion and
   restoration, each without a cutover record:
   - the frame `rid(p)` equals the run the prospective acceptance names, and equals the admitted `rid(p)` after the
     real integration (catalogue §10.2, SD-25);
   - after integration that acceptance is `in_run`;
   - the frame `ACC(p) == [j]`, which equals the post-integration `ACC(p)` (Manual §7.5; catalogue §7.4-§7.6;
     R5);
   - restoration excludes the former tenure's acceptance in both the frame and the admitted state (catalogue §19.4,
     §7.6 condition 4);
   - keep the integration, binding, preflight and `ENACTMENT_MISSING` assertions already in the trajectory.

   The `/3` observations can stay as a printed or recorded *divergence diagnostic* under F1. They must not become
   an expected value: they contradict §10.2.
3. **Record the D4 reading through the detailing's owner**: a gate-lift plan revision or the 7a build closeout
   record, plus the L10 disclosure. The row to add to R1's revision table:

   > `/4`: frame run and prospective `ACC` use the `(subject, enactment)` prospective tenure for **every** tenure
   > start (promotion, restoration, cutover). Owners: catalogue §10.2 and §7.4-§7.6, Manual §7.5, R5. `/1`-`/3`
   > keep their built values (see F1).

   Recording it needs no stakeholder question. It is a D4 reading that the owners already force for the run and
   that R5 already states for `ACC`.
4. Then run the full suite once on the repaired candidate. The follow-up correctly says this is still owed.

## Other findings

- **F1 (material; outside 7a; earliest owner is the D4 realisation of catalogue §10.2 in `derivation/runs.py`,
  the run work under SD-25/SD-26 and its register rows; route through the gate-lift plan or L10 to the
  stakeholder).**
  - What happens: on `/3`, a promotion that leaves `p`'s bytes, scope and kind unchanged gets frame
    `rid(p) = admitted_run(...)`, the run of the event before it. After the integration `k`, `admitted_run` takes
    `event = max(changed, τ(p)) = k`, so the run becomes `enactment:X`. Every acceptance, gate decision and
    revision-assessment entry made in that frame therefore names a run that is not the subject's run once `X`
    integrates. This was executed for D3, where `in_run` is False but nothing consumes it.
  - Consequence, by reasoning, not executed: for a `NATIVE` D1/D2 subject the bound prospective acceptance fails
    `tgt` (§10.2 currency) right after the integration it enabled. The subject would be invalid despite a binding
    acceptance, and `REVIEW(p, r)` and `ACCEPT`/`GATE` would re-derive in the new run.
  - Scope: `Runs.rid` is the same on every system apart from the `/4` branch, so `/1` and `/2` share this
    (from the code, not executed). The real shadow ledger is on `/1`, but F1/observe-only admits no such
    integration there, so it is latent.
  - Repair: fixing old systems would change their frame derivations and replay. R1 and SD-229 freeze those
    semantics, so 7a must not patch them. Whether to repair them, and on which system, belongs to the run owner
    and the stakeholder.
  - Not a SERIOUS CHALLENGE: §10.2 itself is coherent. This is a D4 departure in integrated code.
- **Follow-up tests for N1, N2 and N7: sound.**
  - N1 (`test_membership_move_into_cutover_subject_is_not_covered`) and N2
    (`test_undeclared_merge_branch_cutover_integration_is_unsupported_on_readback`) are my P2/P3 probes, adapted
    faithfully. I reran them against my own surviving mutants from the first review: N1 kills the coverage mutant,
    and N2 kills the fallback mutant in both its cold and checkpoint subtests (`review-n3/mutant-*.log`).
  - N7 freeze (`test_admitted_blocking_challenge_freezes_mode_only_cutover_frame`) uses an actually admitted
    signed challenge. It checks `no_frame="freeze"`, `FREEZE_SOURCE`, that the admitted mode is unchanged and that
    the carrier is still pending. It is sound, and the report states its limit (one BLOCKED case).
  - N7 adoption (`test_records_only_adoption_cannot_borrow_pending_cutover`) is sound but weak. Any adoption frame
    has `enactment=None`, so `cutovers` is empty by construction. It pins that construction and nothing more,
    which is acceptable.
  - Existing expected values are unchanged.
  - Docstrings: the docstrings of the two parity tests cite R1/R5 and Manual §7.6/§19.4 for an expected value
    (`/4 == /3`) that those owners do not fix. Rewrite them with the repair.
- The follow-up's N4-N6 disclosures are accurate. N5's account of partial overlap with `Workflow.covered` and
  `tightens_to_current` is reasonable. I did not re-verify it.

## Executed evidence

The pinned interpreter, `PYTHONPATH=src -B`. `/proc/loadavg` 1-minute load was 6.5-6.7. At most two jobs.

| Check | Result | Receipt |
|---|---|---|
| The four 7a modules plus `native_parity` at `5b7d6543` | 50 run: **48 pass, 2 fail** (the two parity tests, as reported) | `review-n3/focused-5b7d6543.log` |
| N3 probe (`/3` and `/4`, promotion and restoration) | the table above | `review-n3/n3-probe.log`, `review-n3/test_review_n3_probe.py` |
| The new N1 test against my coverage mutant | KILLED | `review-n3/mutant-own-coverage-includes-moves-into-subject.log` |
| The new N2 test against my fallback mutant | KILLED (both subtests) | `review-n3/mutant-own-readback-drops-rebase-fallback.log` |

**Not run or not examined:**
- The full SSDS suite at `5b7d6543`. It cannot pass with the two red tests, and it is owed after the repair.
- A NATIVE D1/D2 trajectory showing F1's validity consequence; that consequence is reasoned.
- `/1` and `/2` executions of F1; reasoned from the code.
- Slice 4 and 7b.
- Any other existing test that may encode `/3` run values.

## What could change a later verdict

- **Slice 4, T9 (D1/D2 counting):** revising-review obligation identity (`revising_review_id` contains the run),
  `in_run` of `ACCEPTANCE`, `GATE_DECISION ACCEPT` and `revision_assessments`, and readiness of `ACCEPT`/`GATE` for
  a NATIVE D1/D2 subject whose tenure starts in the carrier. On `/4` these stay consistent from the frame through
  integration.
- **T13:** the frame's obligation set for promotion and restoration carriers differs between `/3` and `/4` through
  frame `valid(p)`. A parity oracle across systems would flag this falsely.
- **7b-ii (unit-native entry, carve-out promotion) and 7b-iv (re-cutover as a new enactment and run):** both
  depend on the same shared tenure-start classification. If `/4` were narrowed to cutovers, every native promotion
  on `/4` would carry F1's mismatch into them.
- **Under F1:** any existing or future `/3` fixture that integrates a byte-unchanged promotion of a NATIVE D1/D2
  subject.

## Required answers

- **Material findings:**
  - N3 is settled as (b) plus a recorded D4 reading. The `/4` behaviour is what the owners require, and the two
    parity tests are the thing to change.
  - New finding F1: the built `/3` (and, from the code, `/1`/`/2`) frame run for a byte-unchanged promotion
    departs from catalogue §10.2. It is routed to its owner and is not a 7a blocker.
  - The follow-up's N1, N2 and N7 tests are sound.
  - No SERIOUS CHALLENGE and no scientific finding. No agents were launched.
- **Realized results or gate evidence:** engineering review evidence only: fixture test, probe and mutant runs. No
  scientific results and no gate evidence. Examined: the owner texts cited above; the follow-up diff, report and
  logs; 50 focused tests; one 4-case probe; two mutant reruns. Materially unexamined: as listed above.
- **Variants:** none of analysis, pipeline, model or parameter kind. I ran:
  - one probe file, once, covering 4 system/trajectory cases, written before its results were seen;
  - one focused-test run;
  - two mutant reruns, reusing the copies from my first review with the follow-up's test files copied in.

  The selection criterion was the owners' expected behaviour. There was no held-out data. Lineage: `34620741`, then
  `5b7d6543` and my earlier review copies. Nothing was delegated or resumed.
