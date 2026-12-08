<!-- Verbatim record, saved by Claude for plan revision 239, from scratch-l9-2026-11-20/A21-REV4-CHECK-CLAUDE.md (trailing whitespace stripped). -->
# Same-family check of A21 draft revision 4 (`f30e2381`)

**NO-PASS.** Two blockers (CB1, CB2) and seven notes. There is no SERIOUS CHALLENGE: SD-308's authority is sound and
term (3)(c)'s normative text realizes it. Both defects are in what revision 4 says term (3) gives, or how it pins it,
in particular states.

Checker: Claude (Opus 5.5), Claude-family AI, independent same-family checker, governing SSDP 7.2.1. I checked
`claude/a21-draft` at `f30e2381` (draft revision 4) in my own clone `/tmp/claude-1000/a21-check4`, diffed against
revision 3 `539bb5cb`. Inputs: the Codex check Part 2 (`7b0-slice2/CODEX-A20-A21-CHECK.md`) and record items 159
(SD-306) and 160 (SD-308) at `a31c20f4` (`/tmp/claude-1000/round-239`). Owner blobs at the candidate: Manual
`1741c8a5` and catalogue `1ef3aa4b`, as the draft states. `619508e4` is an ancestor of the candidate, and the
candidate changes only the draft. `git diff --check` is clean. Every replace/insert anchor in §4 occurs exactly once
in its owner.

## SERIOUS CHALLENGE

None.

## Blockers

### CB1. The own-frame and enacted states are not `F`: they take ordinary validity, which is `T` in the natural carrier configuration

- **Where:**
  - §2 R-6, bullet *Pending, abandoned, own frame, enacted* ("both give `F`");
  - §5 row R10, After column ("`F` in its own frame and once its enactment integrates (it acts)");
  - §6 C2-10, the *own frame* and *enacted* bullets;
  - §6 *Modules to run* ("A subject with a bound, acting prospective acceptance stays `F`").
- **Authority:** the draft's own catalogue paragraph says that when some member of `ACC(s)` acts, `j₀` is absent and
  the value is the join over `ACC(s)` as before. §3 and row N1 say the same.
- **The defect.** Take a cutover carrier's prospective passing acceptance on the subject's current triple, the R10
  example. In its own frame, and after its enactment integrates, that acceptance is a member of `ACC(s)`:
  - in the frame, the mode is `NATIVE`, the acceptance kind is `ACCEPTANCE`, and it passes the prospective filter;
  - after integration, it binds `τ(s)`.

  It acts, so the fallback is off by the acting test. (c) is redundant there. `valid(s)` is then the ordinary join,
  which is `T` whenever that acceptance is current with its kinds, gates and evidence.
- **Probe.** The 7b-iv `Recut` composition (`_recutover_fixture.fixture()`, `first()`: proposal, carrier, cutover,
  frame acceptance `j1`, review, integration) gives these values in the enacted state:
  - `s1` `NATIVE`, D3, `τ = 9`;
  - `j1` `PASS`, position 7, `acts` true, `counts_for_tenure` true, `current` 2;
  - `ACC = [j1]`, and `valid(s1) = 2` (`T`).

  This ran on `/4` schema 1 with the pre-A21 owners. A21 leaves the join unchanged when a member acts, so the value
  is the same on its route.
- **Consequence.** R10 and C2-10 forecast `F` where the real owner gives `T`. If a build contrives `F` (a missing
  gate), it pins R-1's acting test, not (c)'s "passing and acting" clause.
- **Minimal repair.**
  - In R-6 and R10, say that in its own frame and once its enactment integrates, the passing acceptance acts, so the
    fallback is off (by the acting test where it is in `ACC(s)`, otherwise by (c)). The value is ordinary validity:
    `T` when the acceptance is current with its kinds, gates and evidence, else `F`.
  - In C2-10, assert for those two states that `j₀` is absent, so the value equals ordinary validity. To isolate (c)
    rather than the acting test, also use either a configuration where that value is `F` with the acceptance in
    `ACC` (a required gate missing, as in R15), or a passing acceptance on `s` that acts but is not in `ACC(s)`.
  - In *Modules to run*, replace "stays `F`" with "keeps its value".

### CB2. C2-10's new-tenure-frame candidate cannot be built, and a buildable route exists, so M-ordinal should not stay optional

- **Where:** §6 C2-10, the *new-tenure frame* bullet ("a candidate is R9's subject in a frame that changes its domain
  or kind with its scope and revision unchanged. If none exists, the build says so and M-ordinal stays unkilled");
  §8 ("Whether R18's new-tenure frame can be constructed … is not examined"). This is doubt 2.
- **Authority:** SD-308 requires the tenure test for a prospective `/4` frame to be stated through the own-enactment
  filter. M-ordinal is the only pin of that clause. Codex blocker 2 set the precedent for this case: where a
  construction exists, the discriminating cell is made mandatory.
- **Why the named candidate fails.** Both reasons are read from source:
  1. `derivation/structural.py` refuses a kind or domain change of a unit present on both sides with
     `SCHEMA_UNSUPPORTED` ("a kind or domain change needs the old owner's release (Q-F6 (ii))"). `Frame.no_frame`
     then returns `"ill-formed"`, so `D_n[X]` does not exist. Domain is derived from kind (`Structure.domain`).
  2. Even without that refusal, `State.prospective_tenure` is `Frame.starts_tenure`, that is, membership in
     `structural.tenure_starts`. That set holds only promotions, restorations, the frame's cutovers and `NATIVE`
     destinations of unit-cutover mode moves. A kind change of an existing subject is not among them, so the frame
     would take the admitted-`τ` branch and give `F`.
- **A route that works (probe).** Use a cutover frame whose subject has an admitted passing `ACCEPTANCE` in its
  current, pre-cutover tenure. Through the `Recut` composition, I admitted an `ADMITTED`-frame passing `ACCEPTANCE`
  on `s1` (`LEGACY`, D3) at position 5, then the proposal, the carrier and the cutover record. Results:
  - **Admitted state:** `τ(s1) = 0`; the acceptance acts and `counts_for_tenure` is true.
  - **Cutover frame:** the mode is `NATIVE`, and `prospective_tenure` is true. `State.tenure` in the frame returns
    the admitted ordinal 0. The acceptance acts, but `counts_for_tenure` is **false**.
  - **The triple** is unchanged between the admitted state and the frame.

  So M-ordinal counts the acceptance (`F`) where the filter excludes it (`P`), with scope and revision unchanged.
  A second probe, on `/4` with activated schema 2 (`a19` true), admitted a passing `ADMITTED` `ACCEPTANCE` on an
  `UNGOVERNED` D3 subject; it acts and counts for that tenure. So the ingredient also exists for an `UNGOVERNED`
  subject on the A21 route. The acceptance may be on the exact triple, which is excluded from `ACC` in the frame, or
  on an older triple.
- **Minimal repair.**
  - Replace the candidate with this cutover-frame construction on a schema-2 `/4` fixture. The cell asserts
    `prospective_tenure`, the frame's `State.tenure` at or below the acceptance's position, that the acceptance
    acts, and that (a), (b) and (d) hold in the frame, before checking `P`.
  - Make the cell mandatory, as a forecast with signed execution owed at build, and drop "M-ordinal stays unkilled".
  - Update §8 to match.

## Notes

1. **Doubt 1, the reading I hold: the author's, with no stakeholder question needed.** SD-306's literal test reads
   "admitted at or after its tenure start or bound to it". In a frame that starts a new tenure, the subject's tenure
   is that prospective tenure. An `ADMITTED` adverse acceptance of the old tenure was admitted before it starts. It
   can never be bound to it, since `binds_tenure` and `_prospective_candidate` both reject `ADMITTED` records. So
   the literal test applied to the frame's own tenure excludes it, exactly as the admitted state does after the
   integration at `k`, where it lies before `τ = k` and is unbound.
   - What reading the admitted ordinal in the frame would do instead is what SD-308's last clause sets aside. That
     clause is not limited to passing acceptances.
   - (d) still blocks a standing adverse acceptance on the frame's exact current triple. A cutover keeps the triple,
     so (d) is effective there.
   - Manual §5.10's all-state veto acts through ordinary validity and is untouched.

   This loosens nothing the stakeholder kept. Recommend one explicit sentence in R-6 (and S-46): "in a new-tenure
   frame, as after its integration, an earlier tenure's adverse acceptance on another triple does not block; (d)
   keeps the exact-triple one."
2. **R10a's "`F` in every state" overclaims.** In another carrier's new-tenure frame, and after another carrier
   starts a new tenure, R10a's adverse acceptance of a different enactment meets no `ten`. That is the literal
   result. Restrict the claim to the admitted state, its own frame, and its own integration.
3. **C2-10 adverse cell shape.** (d) reads `stands⁻` (`Judgments.stands_adverse`), which does not require acting.
   So a pending adverse frame acceptance on the exact current triple is caught by (d), and M-adverse-acting would
   survive. The header's "(d) holding" forces another triple. Say so and assert it: for example, a carrier that
   changes `s`'s bytes, so the frame triple differs from the admitted one.
4. **Doubt 3, confirmed by probe.**
   - **X7.** I ran a `RequestFixture`/`External` genesis with system `ssds-rules/4` on the fixture path
     (`admit_genesis(fixture_ruleset=True)`), with `model` (`EXTERNAL`, git pin) assigned `LEGACY 7.2.1`, then
     `SchemaFixture.migrate`. Results:
     - `a19` true;
     - `History.mode` is `LEGACY`, and `acceptance_kinds` is `("EXTERNAL_ACCEPTANCE",)`;
     - a `NOT_ACCEPTED` consultation with no import is admitted, acts and is unsuperseded;
     - `ACC = []`, and `valid` is `F`.

     So every premise of C2-13 holds through the real owners.

     Two build details: a record on schema 2 must carry `schema: 2` (`at_schema`), or Admission refuses
     `SCHEMA_UNSUPPORTED`. The `LEGACY` assignment needs no `SHADOW_MODES` patch; `RequestFixture` patches it only
     for `guide`'s `NATIVE`.
   - **X9.** The join gives `T` on `/1` and on `/4` with schema 2 (the same `LEGACY`-mode `EXTERNAL` fixture). The
     old import acts with `current` `F`. The adverse consultation acts unsuperseded. The fresh import, citing a later
     `ACCEPTED` consultation, is current `T`, and `ACC` holds both imports.
5. **Doubt 2's general point.** The catalogue phrase "a frame whose enactment starts `s`'s tenure" is meant as `ACC`'s
   prospective tenure (§7.6, §19.4/§19.5: promotion, restoration, cutover, a `NATIVE` unit-cutover destination). It
   does not mean every governance-signature change. A frame that changes `s`'s scope without one of these keeps the
   admitted `τ`, which fails closed against the post-integration state.
   - R-6's "`State.tenure` … returns the old, admitted ordinal" holds for cutover frames. For promotions and
     restorations it returns `None`.
   - Consider naming the prospective-tenure classification. The term already defers to `ACC`'s own term, so this is
     wording only.
6. **§6 *Modules to run*.** The list calls `test_phase_g_7biv_fence` a schema-2 module, but §6 and §8 say its fixture
   has `a19` false. The `Recut` composition in `test_phase_g_7biv_recutover` is also schema 1 by default, as the probe
   shows: system `/4`, schema 1. Say "the `/4` modules", or mark which ones run schema 2.
7. **Checked and found consistent.**
   - **(c) and SD-308.** (c) realizes SD-308. `ACCEPTANCE` outcomes are `PASS`/`FAIL` only (`ledger/schema.py`), so
     "adverse, or passing and acting" covers SD-306's "any outcome". The adverse test needs no acting. `ten` applies
     to every triple of `s`. There is no §5.2 exception. (d) is unchanged from revision 3.
   - **A13 and R9 keep `F`.** In R8 the carrier's acceptance names the changed bytes, so it is not in `ACC` and (c)
     blocks. In R9 an `ADMITTED` acceptance acts.
   - **Monotonicity.** §5.6 holds: (c) reads `acts`, the frame's enactment and delta, and `bind` from earlier
     integrations.
   - **(a) and (b).** Each carries §19.3's applicability conditions: `reconstruction._scope_interval` and the rest.
     This copies revision 1's option (B) ("copies §19.3's S0 applicability exactly"), so it is never looser than A11.
   - **Blocker 1 (Codex).** Fully repaired in the catalogue paragraph, in M §5.5, §19.2 and §20.2, in §3, and in the
     row qualifiers, with X9 added.
   - **Blocker 2 (Codex).** Fully repaired: X7 and C2-13 are mandatory via genesis.
   - **The Codex notes.** All applied: (a)'s conditions, the C §19.3 inspector reader, X8 at §7 item 11, R-5 and
     R-5b, C2-1, C2-4, C2-5, C2-8, C2-9, C2-15, "at least", the catalogue owning the partition, and S-46's lifecycle.
   - **Internal consistency.** §0-§8, S-46 and the open-question list are consistent, apart from CB1, CB2 and notes 2
     and 6.

## What I ran

All runs were in my clone, one unittest process at a time, with `/tmp/claude-1000/ssds-runtime-20261115/bin/python -B
-m unittest` from `orchestrator/` and `PYTHONPATH=src`. They used fixture homes only, with no network and no real
ledger. Each probe was a throwaway test module, deleted afterwards; the clone is clean at `f30e2381`, and nothing was
committed.
- **X9 on `/1`:** pass.
- **X7 on `/4` schema 2:** pass, after one rerun to add `schema: 2` to the consultation; the first attempt was refused
  `SCHEMA_UNSUPPORTED`.
- **X9 on `/4` schema 2:** pass.
- **R18 ingredient** (an `ADMITTED` `ACCEPTANCE` on an `UNGOVERNED` subject on `/4` schema 2): admitted.
- **R10 enacted state** (`Recut`): `valid(s1) = T`. The first attempt had a probe typo (`State.s`).
- **R18 cutover frame** (`Recut`): filter false, admitted ordinal counts.

I also read the owners statically: `support.py` (`acceptances`, `counts_for_tenure`, `binds_tenure`,
`_prospective_candidate`, `earlier_native_tenure`), `state.py` (`acceptance_kinds`, `acts`, `prospective_tenure`,
`tenure`, `a19`), `frames.py`, `structural.py` (`tenure_starts`, the kind/domain refusal), `mode_moves.py` (GR29,
`cross_mode_moves`), `admission/genesis.py`, `admission/authorize.py` (`_external_codes`, `_acceptance_target`), the
ACCEPTANCE rule in `legality.py`, `judgment.py` (`stands_adverse`), `reconstruction._scope_interval`, M §5.2 and
§5.10, and C §5.5's `ACC`.

## What I did not examine

- A21 is not built, and no leg-2 mutant was run.
- I did not test (a) and (b) in a cutover frame end to end, so CB2's route still owes (a) in the frame at build.
- I did not run the listed pin modules or the full suite.
- Other areas left out:
  - R16 and R17;
  - the `/4` admissibility of frame imports;
  - the policies in use (gates and required kinds);
  - rendering, Dispatcher scheduling and replay;
  - A20 and S-45;
  - whether a schema-2 `Recut` variant exists, which CB2's cell needs.

## Required answers

1. **Material findings.** NO-PASS on CB1 and CB2, with notes 1-7 above. The probes produced these: CB1's `T` in the
   enacted carrier state; CB2's filter/ordinal divergence in a real cutover frame; and confirmation of X7 and X9
   through the real owners. No agents were launched.
2. **Realized results and gate evidence.** Yes. I produced and ran synthetic owner-level probe results (listed under
   "What I ran") as D3 check evidence. They are not gate evidence and were not committed.
   - **Null envelope, examined:** the X7 and X9 histories (`/1`, and `/4` with schema 2), the `Recut` enacted state,
     and the `Recut` cutover frame on `/4` schema 1 for `counts_for_tenure`/`acts`/`tenure` (these read no schema), all
     with the pre-A21 code.
   - **Null envelope, not examined:** everything under "What I did not examine". No D1 or D2 claim and no scientific
     gate was evaluated.
3. **Variants and lineage.** I compared two readings of doubt 1: the frame's own tenure through the filter, against
   the admitted ordinal. The criterion was SD-306's literal text, SD-308's frame clause and agreement with the
   post-integration state. For R18 I compared two candidate constructions: kind/domain change, which is refused, and a
   cutover frame, which works. Two probes were rerun after fixes that did not change the question (CB-neutral): the
   X7 `schema: 2` stamp, and the R10 typo. There is no held-out data and no candidate revision. Lineage:
   `f30e2381`, with the prior records named above.
