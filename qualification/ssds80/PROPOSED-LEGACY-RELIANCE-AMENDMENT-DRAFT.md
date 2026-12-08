# Proposed amendment A21 — provisional reliance on a subject with no acting acceptance (SD-125, SD-302, SD-306, SD-308)

**Accepted as amendment A21 (SD-313, record item 162) on its recommendations, with G2 register revision 20's row S-46, and applied word for word to Manual §§5.5, 19.2, 19.3, 19.5 and 20.2, catalogue §§5.5, 19.2, 19.3, 19.5 and 20.2 and the G2 register.** The text below is kept as accepted. The build and its qualification are owed; SC-G2 stays open, failing closed, until then (SD-302).

**Draft revision 5d, not accepted, not applied, no authority to build.** All three legs are drafted exactly (§4):
- leg 1: §19.2, `LEGACY(p)`;
- leg 2: §19.5, the reconstructed ancestor, realized by option (B) as SD-306 decides and SD-308 narrows;
- leg 3: §20.2, `EXTERNAL`.

A21 is the one complete amendment SD-297's Q3 asks for. SC-A21-1 is answered by SD-306 (record item 159) and closes
when A21 is accepted. The cross-family check's SERIOUS CHALLENGE to SD-306's literal tenure clause is answered by
SD-308 (record item 160). SC-G2 stays open, failing closed (SD-302), until A21 is accepted and built.

Governing SSDP 7.2.1. Author: Claude (Opus 5.5), Claude-family AI, D3 author.
- **Base:** stakeholder record item 159 at `619508e4` (`claude/round-239`), the record that authorizes leg 2. The
  draft's earlier revisions were rebased onto it. Item 160 (SD-308) is at `a31c20f4` on `claude/round-239`, which
  only appends that item to the record; this branch is not rebased onto it.
- **Documents amended:** **M** = `orchestrator/docs/ssds-8.0-architecture.md` (blob `1741c8a5`) and **C** =
  `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (blob `1ef3aa4b`). Both are unchanged since `0044ef3c`.
- **A20:** the A20 (`REREVIEW`) amendment is drafted in parallel and takes S-45. This draft touches no `REREVIEW` or
  row 2 text; SD-307 is A20's.

**Revision 5d change note.** Applies the two notes of Codex's PASS delta check of revision 5c
(`scratch-l9-2026-11-20/7b0-slice2/CODEX-A21-5C-DELTA.md`): the §3 bullet's heading names the ordinary §5.5 equation;
C2-10's `P` control asserts the decision's currency separately, uses a domain-required subject gate, and cites
`test_gate_slice2b.py`'s signed schema-2 frame control. Wording and cell detail only.

**Revision 5c change note.** Applies the notes of the same-family check of revision 5b
(`scratch-l9-2026-11-20/A21-REV5B-CHECK-CLAUDE.md`, PASS with notes): R18's fixture route now uses a passing
`acceptance('s1')` and stops in the cutover frame (N1); C2-10's `P` control needs `gate_holders` and asserts its
eligible set and other factors (N2); the Manual §5.5 and M/C §19.5 summaries are reworded (N3).

**Revision 5b change note.** Applies the blocker of Sol's bounded recheck of revision 5a
(`scratch-l9-2026-11-20/7b0-slice2/CODEX-A20-A21-RECHECK.md`, Part 2): where a member of `ACC(s)` acts, R-6, §3,
R10, the catalogue paragraph, the Manual/catalogue §5.5, §19.2 and §20.2 summaries, S-46 and the row note now give
the full ordinary §5.5 equation (`T`, `P` or `F`) instead of a binary shortcut; X9 uses `current(old) = F`; C2-10
adds an ordinary `P` control; R18's cell names `test_a18_edges.py` `Tenure` as a fixture route.

**Revision 5a change note.** Applies the recheck of revision 5 (`scratch-l9-2026-11-20/A21-REV5-RECHECK-CLAUDE.md`,
PASS with notes): C2-10's gate-missing case checks the join only, not (c) (R1); the "not in `ACC(s)`" isolation is
limited to the enacted state, and the own frame is covered by the acting test and C2-9 (R2); R-6's "fails closed"
is limited to old-tenure records, with the intervening-change edge unexamined (R3).

**Revision 5 change note.** This revision answers the same-family check of revision 4 (`f30e2381`), recorded in
`scratch-l9-2026-11-20/A21-REV4-CHECK-CLAUDE.md`: NO-PASS on CB1 and CB2, no SERIOUS CHALLENGE, term (3)(c) found
to realize SD-308. Every item was verified at source; none is declined.
- **CB1, own frame and enacted.** There the passing acceptance acts, so the fallback is off and the value is ordinary
  validity (`T` when it is current with its kinds, gates and evidence), not `F`. Fixed in §2 R-6, R10's After
  column, C2-10 (assert `j₀` absent; isolate (c) with a missing gate or an acting passing acceptance outside
  `ACC(s)`) and *Modules to run* ("keeps its value"). R10a's "every state" is restricted to the admitted state, its
  own frame and its own integration.
- **CB2, R18's construction.** A kind or domain change is refused (`structural.py` `SCHEMA_UNSUPPORTED`) and is not
  in `tenure_starts`. R18 and C2-10's new-tenure cell now use a cutover frame of a subject with an `ADMITTED` passing
  acceptance from its pre-cutover tenure; the cell is mandatory, as a forecast, and M-ordinal is unconditional.
- **Notes.** R-6 and S-46 say that an earlier tenure's adverse acceptance on another triple does not block in a
  new-tenure frame, with (d) keeping the exact triple. C2-10's adverse cell uses another triple, so (d) does not
  mask M-adverse-acting. The catalogue and R-6 name `ACC`'s prospective-tenure classification, and R-6 notes that
  `State.tenure` is `None` for a promotion or restoration. *Modules to run* marks the schema-1 modules. X7 records
  that schema-2 records carry `schema: 2`. §8 is updated.

**Revision 4 change note.** This revision answers Part 2 of the cross-family check of A20 and A21 revision 3 (Codex,
assigned `gpt-6.2-sol`; `scratch-l9-2026-11-20/7b0-slice2/CODEX-A20-A21-CHECK.md`), NO-PASS, and applies SD-308
(record item 160), which accepts that check's narrowing of SD-306's tenure clause. Every item was verified at source;
none is declined.
- **SERIOUS CHALLENGE to the literal tenure clause, by SD-308.** §1 cites SD-308. R-6 is rewritten and no longer open
  (§2, §7 item 4). Term (3)(c) counts a passing acceptance only when it acts, keeps the literal test for adverse
  ones, and states the tenure test `ten(j)` through `ACC`'s own-enactment filter in a `/4` frame that starts the
  tenure, for every triple of `s`. A13's fence and R9 keep `F`. R10 becomes `P` in the admitted state; R10a and R18
  are added. C2-10 pins the pending, abandoned, own-frame, enacted, adverse and new-tenure-frame states. M-acting is
  replaced by M-literal, M-adverse-acting and M-ordinal. S-46 carries the decided reading and its lifecycle.
- **Blocker 1, acting non-current member.** The catalogue text, the M §5.5, §19.2 and §20.2 summaries and §3 now say
  that an acting member disables the fallback and validity is still the join over `ACC(s)`. L3, L4, X3 and N3 assume
  no other qualifying member. X9, the restored import, is added beside X8 and to E-3's cells.
- **Blocker 2, X7.** X7 is constructed by the genesis route (§5 notes). It and M-overlap's cell C2-13 are mandatory,
  pinned through the real owners, as a forecast with signed execution owed at build.
- **Notes.** (a) and (b) both carry §19.3's scope-interval, pre-record source-occurrence, per-unit scope and
  endpoint, and counting and standing conditions. The new C §19.3 sentence forbids only S2 reads of the derived
  status, keeping the inspector's reader. X8's conservative reading goes to the §20.2 owner (§7 item 11). R-5 and
  R-5b stay stakeholder questions, with the checker's position recorded (§7 item 2). Cells C2-1 (D3 `PARTIAL`
  negative for M-min), C2-4, C2-5, C2-8, C2-9 (isolates M-tenure) and C2-15 (shapes asserted before `F`) are refined.
  The M §19.5 summary says "at least" the minimum, and both Manual summaries leave the complete test to the
  catalogue. §6's pin changes are marked as forecasts.

**Revision 3 change note.** This revision answers the same-family recheck of revision 2 (`e1756710`), recorded in
`scratch-l9-2026-11-20/A21-RECHECK-CLAUDE.md`. The recheck was NO-PASS on RB1 only, with no SERIOUS CHALLENGE.

- **RB1, loss boundary.** Term (3)(a) now also requires the exact-triple record to hold across every loss boundary
  (`cont`, §5.3), as §19.3's status reads it. Term (3)(b) counts withheld lower records, so it fails closed: this is
  the coordinator's choice and the stricter reading. Applied in the catalogue term, the Manual §19.5 edit and S-46.
  Row R16 and mutant M-cont are added.
- **RN1, term (2).** X6's "since-superseded" case is effectively empty, because only an adverse consultation
  supersedes a consultation. New row X8: an adverse then `ACCEPTED` consultation with no import stays `F`. Term (2)
  reads any acting adverse consultation, not the latest one.
- **RN2, §1.** Cites revision 1's `base > F` parenthesis as the text SD-306 chose.
- **RN3, Manual §19.5 summary.** Adds (d) and "admitted in or bound to its tenure".
- **RN4, wording.** "Exactly one term holds" becomes "one holds (the terms are disjoint, §3)".
- **RN5, X7.** X7's buildability is flagged; M-overlap's cell depends on it.
- **RN6 and RN7, R-5 and (d).** R-5 now states how required judgment kinds behave for `UNGOVERNED` subjects (still
  binding; offered as an extension). §3 explains why (d) does not block an adverse `REVIEW` or `CONFORMANCE`.
- **RN8, cells.** C2-8 asserts P3's shape. C2-4 fixes a threshold under which it kills M-currency.
- **R-6.** Sub-question 4 now presents both readings neutrally: the literal one (the author's recommendation) and the
  narrowing (the checker's recommendation).

**Revision 2 change note.**
- **Leg 2, exact text.** Leg 2's exact catalogue and Manual text under SD-306:
  - C §5.5 term (3);
  - M §5.5;
  - M/C §19.3 (A11's "makes nothing valid" sentence names the new reader);
  - M/C §19.5's first paragraph.
- **Threshold.** The per-domain cutover minimum (M §0.6, policy `reconstruction_minimum`).
- **Two new readings:**
  - R-5: in leg 2's term the required human gates are read as empty, and a standing gate `REJECT` blocks.
  - R-6: SD-306's tenure clause is read literally.
- **Defect in revision 1, self-found.** Legs 1 and 3 overlapped on an `EXTERNAL` subject in `LEGACY(p)` mode, so leg
  1 could give `P` around leg 3's adverse-consultation clause. The three terms now partition subjects by kind and
  mode.
- **S-46.** A proposed register row (provisional number) covering all of A21.
- **§0.** Now a record of SC-A21-1 answered by SD-306. The analysis is kept and the unchosen options are marked.
- **§5.** Leg 2's populations are added.
- **§6.** Leg 2's build cells, pins and mutants are added.
- **Premise probe P4.** One uncommitted author probe of the fenced state, removed afterwards: the tenure clause holds
  there through `bind`. P4 also found that the existing fence fixture is not on the A21 route, so a new schema-2 `/4`
  fenced cell is owed.

**Revision 1 change note.** Revision 1 answered the same-family check of revision 0
(`scratch-l9-2026-11-20/A21-CHECK-CLAUDE.md`), which sustained SC-A21-1.
- **B1:** the fallback keys on "no member of `ACC(s)` acts".
- **B2:** leg 3 excludes an acting, unsuperseded adverse consultation of the current triple.
- **B3:** the Manual keys on `ACC(s)`.
- **Options:**
  - the status is described as non-monotone;
  - (B)'s tenure clause uses `ACC`'s own tenure term;
  - B-flat was added;
  - (D) was reworded.
- **Notes N1-N5:** applied.
- **§6:** the pins were sample-verified by the check's mutant run.

## 0. SERIOUS CHALLENGE SC-A21-1 — answered by SD-306 (record)

**Raised** at revision 0 (`e13c84ba`). It was **sustained** and reproduced by the independent same-family check (probes
P1a, P1b and P3), and **answered** by SD-306 (record item 159): option (B). It closes when A21 is accepted. The
analysis is kept because it is the reason leg 2 reads no derived status. SD-308 (record item 160) later narrowed
(B)'s tenure clause (§2 R-6); the rest of (B) stands.

**The conflict.** No accepted text states it alone; it arises from composing three directives:
- SD-125: the §19.5 leg "needs a 'reconstructed ancestor' predicate";
- SD-134: "A11 supplies the reconstruction-status predicate it needs";
- A11 proposal §5: SC-G2's amendment "reads §19.3's status for its §19.5 leg".

Three things are set against them:
- **§19.3's status reads S2.** M §19.3 makes it "the minimum over the counting records that stand there and apply to
  its current triple", applying across a revision through "a path of current, unvetoed" equivalences. An
  `EQUIVALENCE`'s mechanical minimum carries `validity` on `gov(u)` (C §4.3), so the status reads S2 currency and
  `valid` of upstream subjects. The code's `_equivalence_paths` keeps an edge only if `support.current(rid) == T`.
- **M §5.6:** "S2 is monotone … exactly one least fixed point", with cycles forced to `F`.
- **M §5.8:** "S3 holds the non-monotone functions nothing below reads".

**Why it cannot be read in S2.** The status is a minimum over a set that grows with currency, and it is `OPAQUE` when
the set is empty, so it is non-monotone.
- **Antitone (P1a).** A `PARTIAL` record on `r1` and a `RECONSTRUCTED` record on `r2 = cur`, bridged by
  `q: r1 → r2` with basis `validity(g)`. The status is `PARTIAL` while `g` is valid and `RECONSTRUCTED` once `g`
  fails. With the D1-D3 threshold, downstream reliance would rise when upstream validity falls. If `q` lies on a
  forced cycle, the clamp fails open.
- **Monotone (P1b).** With the `r2` record absent, the status is `PARTIAL` while `g` is valid and `OPAQUE` once it
  fails.
- **Scope (P3).** In `test_phase_g_7biv_fence` T9's fenced state, `s1` is `NATIVE` on the returned bytes `r0` with
  `ACC = []` and `valid = F`, and its status is `RECONSTRUCTED` from the cutover's own condition-1 record. A
  status-only leg would turn A13's "invalid on the returned bytes" (M §19.5, SD-252) into `P`.

**Options as put, and the decision.**
- **(B) — chosen (SD-306).** An S0/S1 surrogate, conservative against §19.3: a record on the exact current triple;
  every record bridged by acting, unvetoed (`base > F`) equivalences at the minimum; and a tenure clause in
  `ACC`'s own term, narrowed by SD-308. It keeps §5.6 and A13's `F`. Realized as term (3) in §4.
- **(A) exact-triple surrogate — not chosen.** It fails open against A11 (P1a) and turns P3 to `P`.
- **(B-flat) every record of the current scope, no walk — not chosen.** Simpler, but blocks on stale lower records of
  meaning-changed revisions.
- **(C) amend §5.6/§5.8 — not chosen.** It inherits both directions and the clamp fail-open.
- **(D) narrow SD-125's §19.5 twin to `F` — not chosen.**
- **(E) two-pass solve — not chosen.**

## 1. Purpose and the decisions implemented

SC-G2 (Phase G plan §3.6): M §19.2 says "Native work relying on a legacy subject without an imported acceptance is
provisional" (`P`). M §5.5 and C §5.5 give `F`, since the `⋁` over an empty `ACC(s)` is `F` (`support.py` `_valid`).
The same wording recurs in §19.5 and §20.2.

The decisions:
- **SD-125:** option (b): "a `validity` entry on a `LEGACY(p)` (or `EXTERNAL`, or reconstructed-ancestor) subject
  with an empty `ACC` is satisfied at `P`, changing catalogue §5.5's `sat(validity)`" (Phase G plan line 480).
- **SD-302:** draft it now as A21, checked by both families, and brought for acceptance before L10.
- **SD-304 (c):** if A21 is accepted and built before L10, SC-G2's `P` cases are built and executed.
- **SD-306:** the §19.5 leg is option (B). SD-306 states it as follows. Reliance is provisional only when two
  conditions hold:
  - a standing counting record on the exact current triple, and every standing counting record of the current scope
    bridged to it by acting, unvetoed equivalences of A11's three classes, reach the minimum status;
  - no `ACCEPTANCE` of any outcome, on any triple of the subject, is admitted at or after its tenure start or bound
    to it (§7.6).

  SD-306 also keeps §5.6 and A13's `F`, and amends A11's "makes nothing valid" sentence to name this reader.

  **The text SD-306 chose (RN2).** SD-306 adopts "option (B) of the draft's §0 (revision 1, `0926b70f`)". That
  option bridges through "acting, unvetoed (`base > F`) equivalences". So SD-306's summary phrase "acting, unvetoed
  equivalences" is read with that parenthesis: a hop counts when its `base` is above `F`. That excludes hops that are
  superseded, revoked or blocked, not continuous across a loss boundary, failing their target condition, vetoed or
  non-independent.

  Reading the phrase as "acting and unvetoed only" would let such hops bridge. That would count more lower records,
  so it would be stricter. Both readings contain §19.3's applying set; this draft follows the chosen text.
- **SD-308 (record item 160)** narrows SD-306's tenure clause. A **passing** acceptance counts only if it acts in the
  evaluated state. An adverse acceptance keeps the literal in-tenure or bound test, and (d)'s exact-triple standing
  adverse protection is unchanged. The tenure test for a prospective `/4` frame is stated explicitly through the
  existing own-enactment filter. A13's fenced subject stays `F`. No Manual exception to §5.2 is made, and the rest of
  SD-306 stands.

## 2. Readings this draft takes (each confirmed in §7)

- **R-1, no acting member of `ACC`.**
  - *Which wording.* SD-125's summary says "no current acceptance"; the option it adopted says "an empty `ACC`". The
    draft follows the option's words, in their acting form.
  - *Why not the literal summary.* It would turn a non-current import into `P`, which SD-297's accepted Q3 forbids
    ("must preserve adverse/loss/quarantine restrictions").
  - *Why the acting form.* `ACC(s)` also holds pending and abandoned frame imports (check probe P2); reading their
    mere presence would let a candidate move the admitted state, against M §5.2.
  - *Not verified.* That such a frame import is admissible on signed `/4`.
- **R-2, every other factor unchanged.** The fallback stands in only for the missing acceptance. Required judgment
  kinds, required evidence, `base`, `ok` and `qual` still bind (A19 effect 1: "every other support factor is
  unchanged"). The gate conjunct follows A19's mode rule in legs 1 and 3, and R-5 in leg 2.
- **R-3, system scope.** A21 is in force exactly where A19 is: `ssds-rules/4` with activated schema 2
  (`derivation/state.py` `a19`). Frozen `/1`-`/3` (SD-229, SD-267) and schema-1 `/4` keep `F`; old cores and receipts
  acquire no new meaning.
- **R-4, Admission.** A `P` basis entry is satisfied (M §8.3 step 6's stale test is `F` only; `support.py`
  `stale_entries`). So a record relying on such a subject is admitted at `P`, and its obligations discharge only
  provisionally, where policy or an override permits (M §10.4, §10.5, unchanged).
- **R-5, leg 2's gate conjunct is read as empty; a standing gate `REJECT` blocks (new; needs acceptance).**
  - *Why.* Under R-2 alone, leg 2 would need a passing eligible decision on every policy gate. An `UNGOVERNED` subject
    never has a decidable gate (`Workflow.decidable_gates` is `NATIVE`, or A19's `LEGACY` item gates), so leg 2 would
    be inert for every `UNGOVERNED` subject in a domain whose policy names gates. A `NATIVE` unit would also need its
    gate decided before its acceptance. M §19.5 and C §19.5 count the gate as part of acceptance ("accepted only
    through its owner's acceptance (human-gated where policy requires); until then descendants relying on it are
    provisional"), so a missing gate is part of "until then".
  - *What still binds.* An adverse gate decision is an adverse fact SD-297 Q3 keeps, so a standing gate `REJECT` on
    the exact current triple keeps the fallback off. Required kinds and evidence bind as R-2 says.
  - *Alternative.* Uniform R-2: leg 2 is narrower, and inert for gated `UNGOVERNED` subjects.
  - *Required judgment kinds (RN6).* R-5 covers gates only. A domain whose policy names required judgment kinds still
    needs a passing judgment of each kind on the triple. For an `UNGOVERNED` subject such judgments are no more
    obtainable than gate decisions, so in such a domain leg 2 is inert for `UNGOVERNED` subjects. It also remains so
    for `NATIVE` subjects until the kinds are in.
    - *The draft keeps them binding.* A19 effect 1 kept them for `LEGACY` (pinned at `test_a19_legacy_approvals`
      l.385), and they need not be part of the acceptance act.
    - *Possible extension, R-5b.* Read required kinds as empty under term (3) too, with a standing adverse judgment of
      a required kind on the exact triple blocking. That is sub-question 2b.
    - *Not examined.* Whether any policy in use names required kinds.
- **R-6, the tenure clause, as SD-308 decides (no longer open).** Term (3)(c) applies one tenure test `ten(j)` to
  every `ACCEPTANCE` `j` on any triple of `s`, adverse or passing. `ten(j)` is `ACC`'s own tenure term
  (`Support.counts_for_tenure`, §1.6, §7.6):
  - in a `ssds-rules/4` frame whose enactment starts `s`'s tenure in `ACC`'s prospective sense
    (`State.prospective_tenure`, that is `Frame.starts_tenure`: a promotion, a restoration, a cutover or a `NATIVE`
    unit-cutover destination, §7.6, §19.4, §19.5), the existing own-enactment filter: `j` is a prospective
    acceptance of that frame's own unintegrated enactment with the same proposed structure delta, not excluded by
    SD-254's earlier-native-tenure rule. A frame that changes `s`'s signature in any other way keeps `ACC`'s
    admitted-`τ(s)` reading, which fails closed for old-tenure records. Not examined: an own-enactment frame
    acceptance admitted before an intervening signature change of `s`, which could count by position in the frame
    but bind at the integration;
  - otherwise, `j` is admitted at or after `τ(s)` or `bind(j) = τ(s)`.

  An adverse `j` blocks when `ten(j)` holds, whether or not it acts. A passing `j` blocks only when `ten(j)` holds and
  `j` acts in the evaluated state (M §5.2).
  - *Why the frame branch is stated.* `State.tenure` reads the admitted signature history. In a cutover frame it
    returns the old, admitted ordinal (for a promotion or restoration, `None`). Reusing that ordinal would let an
    acting old-tenure passing acceptance, including one on another triple of `s`, suppress the frame's fallback
    (R18). The own-enactment filter admits no `ADMITTED`-frame record, so it cannot.
  - *Old-tenure adverse acceptances in a new-tenure frame.* As after that frame's integration, an earlier tenure's
    adverse acceptance on another triple does not block there: it was admitted before the new tenure and, being
    `ADMITTED`, never binds to it, so the literal test applied to the frame's own tenure excludes it. (d) keeps the
    exact-triple one, and a cutover keeps the triple.
  - *Pending, abandoned, own frame, enacted.* A passing frame acceptance of a pending or abandoned enactment does not
    act in the admitted state, so it no longer turns `P` to `F` there (R10). In its own frame it acts and passes the
    filter, and once its enactment integrates it acts in every later admitted state, counting when admitted in the
    tenure or bound to it. In both states the fallback is off: by the acting test where the acceptance is in
    `ACC(s)` (on the current triple), otherwise by (c). `valid(s)` is then the full ordinary §5.5 equation, factors
    outside the join included: `T` when everything is `T`, `F` with a required gate missing, and `P` where an
    ordinary factor caps it (a `QUALIFIED` gate decision's `P` term, a provisional basis).
  - *A13 and R9 keep `F`.* In the fenced state the carrier's passing acceptance is bound to the new tenure (admitted
    at position 8, tenure 10) **and** acts, since its enactment integrated (P4; the recheck's P3 rerun). So (c) still
    fails and A13's fenced subject stays `F`. In R9 an earlier passing acceptance admitted in the ongoing `NATIVE`
    tenure acts, so it still blocks.
  - *Monotonicity.* `acts`, the frame's enactment and structure delta, and `bind` are S0 facts or read earlier
    integrations' derivations, so (c) adds no S2 edge.

## 3. Composition: with A19, and between the three legs

- **With A19.**
  - *SD-125 is untouched.* A19 realizes no part of SD-125 and makes none of it moot. A19 effect 1 concerns a
    `LEGACY(p)` subject *with* a current import; A21 concerns a subject with no acting one.
  - *A19 keeps leg 1 monotone in the import.* An acting current import never lowers a `LEGACY` subject below its
    fallback.
  - *What A21 supersedes.* A21 replaces A19's §19.2 deferral sentences, and changes A19's local cells ("no T or new
    P fallback", "content remains invalid until import") to `P` for missing, stale, wrong-scope and old-tenure
    imports. A superseded import stays `F`, and "a gate never substitutes" holds.
  - *What A21 leaves.* A19 effect 2's "lacks that acceptance for validity" holds unchanged (`P` is not `T`).
- **No subject gets two fallbacks.** The terms partition subjects by kind first, then mode:
  - term (2): kind `EXTERNAL`, mode not `UNCLASSIFIED`;
  - term (1): mode `LEGACY(p)`, kind neither `EXTERNAL` nor `UNCLASSIFIED`;
  - term (3): mode `NATIVE` or `UNGOVERNED`, kind neither `EXTERNAL` nor `UNCLASSIFIED`.

  Mode `UNCLASSIFIED` and kind `UNCLASSIFIED` get none. Revision 1's term (1) did not exclude `EXTERNAL`, so an
  `EXTERNAL` subject in `LEGACY(p)` mode could take `P` from term (1) around term (2)'s adverse-consultation clause.
  That is repaired.
- **Leg 2 and `ACC`.** For a `NATIVE` subject, every member of `ACC(s)` is a passing `ACCEPTANCE` on the current
  triple that meets `ACC`'s tenure term, which is (c)'s `ten`. So (c) implies that no member of `ACC(s)` acts, which
  is the fallback's acting test. A pending or abandoned frame member may remain in `ACC(s)`, as in legs 1 and 3 (R-1).
  `UNGOVERNED` has no acceptance kind, so `ACC` is always empty there.
- **An acting member disables the fallback; validity follows the ordinary §5.5 equation (all legs).** When some member of `ACC(s)`
  acts, `j₀` is absent and `valid(s)` is the full ordinary §5.5 equation: the join over `ACC(s)` and the factors
  outside it (`base`, `ok`, `qual`), each member's term with its kinds, gates and evidence. An acting member that is
  not current contributes `current = F` to the join and is never replaced by `P`; the value is `F`, `P` or `T` as
  the other members and factors give it. Example (X9): an import stays acting after its cited consultation is
  mandatorily superseded (§20.2), so `current(old) = F`, and a later `ACCEPTED` consultation supports a fresh,
  current import of the same triple, so the join gives `T`.
- **A status record on a `LEGACY` subject** changes nothing: term (1) gives `P` whatever its status, and term (3)
  does not apply.
- **Why (d) names only an adverse `ACCEPTANCE` and a gate `REJECT` (RN7).** Leg 2's `j₀` stands in for the acceptance
  and, under R-5, for the gates. So (d) keeps the adverse facts about exactly those two things, which `j₀` would
  otherwise hide. Every other adverse judgment keeps the reach it has in ordinary validity:
  - a standing `NO_PASS` `REVIEW` or `NONCONFORMANT` `CONFORMANCE` of a required kind vetoes passing judgments of
    that kind (§5.10), and the required-kind conjunct, which still binds in `j₀`'s term (R-2), then gives `F`;
  - one whose kind is not required does not touch validity anywhere, so it does not touch `j₀` either;
  - failing assessments cap at `P` through `qual`, and a challenge on the triple acts through `base`.

  So SD-297 Q3's adverse restrictions are kept wherever ordinary validity keeps them; (d) only restores the two that
  `j₀` replaces. Under sub-question 2b's extension, (d) would also name a standing adverse judgment of a required
  kind.

## 4. Exact owner edits

Append to **C §5.5**, after the paragraph "A19 effect 1 — LEGACY subject validity.":

> **A21 — reliance on a subject with no acting acceptance [SD-125, SD-302, SD-306, SD-308].** In `valid(s)` only, when no
> member of `ACC(s)` acts in the evaluated state (§5.2) and `prov(s)` holds, the disjunction over `ACC(s)` is
> evaluated as if it had one more member `j₀` with `current(j₀) = P`. In `j₀`'s term the required judgment kinds and
> the required evidence obligations bind as for any member. The required human gates bind under A19's mode rule,
> except under term (3), where they are empty. Every factor outside the disjunction (`base`, `ok`, `qual`) is
> unchanged. `prov(s)` holds when one of these terms holds (they are disjoint by kind and mode):
>
> 1. `s`'s mode in the evaluated state is `LEGACY(p)` and `s` is of neither kind `EXTERNAL` nor kind
>    `UNCLASSIFIED` (§19.2);
> 2. `s` is of kind `EXTERNAL`, its mode is not `UNCLASSIFIED`, and no `EXTERNAL_CONSULTATION` of its current
>    triple with an adverse outcome (`NOT_ACCEPTED`, whatever its reason, `FORK`, `ROLLBACK` or `RETIRED`) acts
>    unsuperseded in the evaluated state (§20.2);
> 3. `s`'s mode in the evaluated state is `NATIVE` or `UNGOVERNED`, `s` is of neither kind `EXTERNAL` nor kind
>    `UNCLASSIFIED`, and `s` is a **reconstructed ancestor** (§19.5). Let `min(s)` be its domain's cutover
>    reconstruction minimum: the policy's `reconstruction_minimum` for the domain, else the default of Manual §0.6.
>    A domain with neither has no reconstructed ancestor. A status record is a `RECONSTRUCTION_PROPOSAL` carrying
>    a status (§19.3). It counts only from an authenticated human whom policy qualifies for acceptance in `s`'s
>    domain or designates for its cutover. It stands until its own author supersedes it or an upheld challenge
>    disposes of it. (a) and (b) read only records that meet these applicability conditions of §19.3's status (its
>    `cont` filter is (a)'s alone): the record names `s`'s current scope, within the uninterrupted interval in
>    which `s` has had that scope; the revision it names occurs in that interval before the record's admission;
>    and, where a unit's revision differs, the per-unit scope and the hop endpoints match as §19.3's walk requires.
>    `s` is a reconstructed ancestor when all of the following hold:
>    - (a) some such standing counting status record names `s`'s exact current triple, at a status of at least
>      `min(s)`, and holds across every loss boundary (`cont`, §5.3);
>    - (b) every such standing counting status record that is **bridged** to the current triple has a status of
>      at least `min(s)`, whether or not it holds across a loss boundary: a withheld lower record still counts
>      here. A record is bridged when it names the current triple. It is also bridged when every unit whose
>      revision differs has an undirected path from its recorded revision to its current one. Each hop of that
>      path must be an `EDITORIAL`, `REPRESENTATION` or `MIGRATION` `EQUIVALENCE` of that unit whose `base` is
>      above `F` (acting, unsuperseded, neither revoked nor blocked, continuous, meeting its target condition,
>      unvetoed and independent). This takes the place of §19.3's "current";
>    - (c) no `ACCEPTANCE` `j` whose target is a triple of `s` (any scope, any revision) meets `ACC`'s tenure term
>      `ten(j)` and is either adverse, or passing and acting in the evaluated state (§5.2). `ten(j)` holds, for
>      every triple of `s` alike, in a `ssds-rules/4` frame whose enactment starts `s`'s tenure as `ACC`'s
>      prospective acceptance reads it (a promotion, a restoration, a cutover or a `NATIVE` unit-cutover
>      destination, §19.4, §19.5), when `j` is a prospective acceptance of that frame's own unintegrated
>      enactment with the same proposed structure that no earlier native tenure excludes (§7.6, SD-254); and
>      otherwise when `j` is admitted at or after `τ(s)` or
>      `bind(j) = τ(s)` (§7.6);
>    - (d) no adverse `ACCEPTANCE` and no gate `REJECT` on `s`'s exact current triple stands (§5.10).
>
>    Term (3) never reads the derived status of §19.3. That status reads S2 currency and is non-monotone in it, so
>    it stays with enactment conditions (§19.5 condition 1) and S3 views. When (a) and (b) both hold, the derived
>    status is also at least `min(s)`, in the admitted state and in frames. The record in (a) is one §19.3 counts,
>    which makes its applying set non-empty. That set is contained in (b)'s, since it holds only records that meet
>    the same conditions, keep `cont` and apply through current hops, and a current hop has `base` above `F`.
>
> When some member of `ACC(s)` acts, `j₀` is absent and `valid(s)` is the full equation above, unchanged, factors
> outside the disjunction included. An acting import or acceptance that is not current contributes `current = F`
> to the disjunction and is never replaced by `P`; the value is whatever the other members and factors give. That
> covers one withheld after a loss boundary, superseded, under a standing challenge, or made non-current by a
> mandatory supersession of its consultation.
>
> `prov` and the acting test read only constants of the solve: S0 and S1 facts (mode, kind, `ACC`'s membership,
> `acts`, outcomes, supersession, the status records' standing, counting, scope interval and revisions,
> equivalences' `base`, `stands⁻`, and a frame's own enactment and structure delta), together with `bind(j)`, which
> reads an earlier integration's derivation. So `prov` is an S2 constant, the static support graph gains no edge,
> and §5.6's monotonicity holds. `sat(validity)` is unchanged in form and reads the amended `valid`. A21 applies
> only where A19 does (schema-2 `ssds-rules/4`).

In **M §5.5**, after "… whether or not that obligation is still required." append:

> Where catalogue §5.5's A21 rule is in force, a subject none of whose acceptances in `ACC(s)` acts, and whose other
> terms hold, is provisional (`P`) instead in these cases; that rule owns their complete partition by kind and mode:
> - a `LEGACY(p)` subject;
> - an `EXTERNAL` subject, unless an adverse consultation of its current triple acts unsuperseded;
> - a reconstructed ancestor (§19.5), whose required human gates are then not read.
>
> An acceptance in `ACC(s)` that acts disables this fallback even when it is not current; validity then follows the
> ordinary rule above, in which a non-current one supports nothing.

In **M §19.2 and C §19.2**, replace the two sentences beginning "Catalogue §§5.5 and 10.4 own A19's subject and item
rules." with:

> Catalogue §§5.5 and 10.4 own A19's subject and item rules; catalogue §5.5's A21 rule makes that reliance `P`
> (SD-125). An acting import that is no longer current disables that fallback, and supports nothing; validity then
> follows the ordinary rule.

In **M §19.3**, replace "A status record carries no independence requirement and makes nothing valid: it is a fact
that other rules read (cutover condition 1, §19.5), and every acceptance and gate those rules also require keeps its
own requirements." with:

> A status record carries no independence requirement and makes nothing valid. It is a fact that other rules read:
> cutover condition 1 reads the status (§19.5), and §19.5's provisional reliance reads the records themselves through
> catalogue §5.5's A21 reconstructed-ancestor test, never the derived status. Every acceptance and gate those rules
> also require keeps its own requirements. *[Amendment A21, SD-306.]*

In **C §19.3**, after "(proposals alone enact nothing)." insert:

> §5.5's A21 term (3) reads standing counting status records and the `base` of equivalences directly. The derived
> status reads S2 currency, so nothing in S2 reads it (SD-306); enactment conditions (§19.5 condition 1) and the
> inspector's view keep reading it.

In **M §19.5**, first paragraph, replace "a proposed upstream unit is accepted only through its owner's acceptance,
descendants relying on it stay provisional meanwhile, and no D4 behavior creates accepted authority." with:

> a proposed upstream unit is accepted only through its owner's acceptance. Meanwhile descendants relying on it are
> provisional while it is a reconstructed ancestor, and otherwise follow the catalogue's ordinary rule. A
> reconstructed ancestor has at least these marks; catalogue §5.5's A21 term (3) owns the complete test:
> - an authorized human's status record at least at its domain's cutover minimum on its exact current triple,
>   holding across every loss boundary;
> - no lower such record bridged to that triple, withheld or not;
> - no acting passing acceptance, and no adverse acceptance, admitted in or bound to its tenure (in a frame that
>   starts its tenure, of that frame's own enactment);
> - no standing adverse acceptance or gate rejection on that triple.
>
> No D4 behavior creates accepted authority. *[Amendment A21, SD-306, SD-308.]*

In **C §19.5**, first paragraph, replace "until then descendants relying on it are provisional, and no D4 behavior
creates accepted authority." with:

> until then descendants relying on it are provisional while it is a reconstructed ancestor (§5.5, A21 term (3)), and
> otherwise follow the ordinary rule (§5.5); no D4 behavior creates accepted authority.

In **M §20.2 and C §20.2**, replace "Without one, native reliance on the external unit is provisional." with:

> Without one, native reliance on the external unit is provisional (catalogue §5.5, A21), unless a consultation of
> its current triple with an adverse outcome acts unsuperseded. An import that acts but is no longer current, as
> after a mandatory supersession below, disables that fallback and supports nothing; validity then follows the
> ordinary rule.

**Lifecycle lines on acceptance**, in A19's format:
- a front-matter line `amendment_a21: accepted (SD-…; stakeholder decision record item …); …`;
- an `AMENDMENT A21: ACCEPTED (…)` status block naming the checks, SC-G2 and SC-A21-1 answered (SD-306), and the
  catalogue text applied with it.

**Inspectability (within this amendment's proposed scope).** The status view already returns "provisional" for
`valid = P` (`derivation/queries.py` `status`). A never-imported `LEGACY` or `EXTERNAL` subject and a reconstructed
ancestor move there from "stale" or "unclassified", and every dependent record's currency shows `P`.
- **Proposed default:** briefs and the inspector name the subject whose missing acceptance makes a value provisional,
  and for term (3) the counting status records read.
- **What it reuses:** the existing provisional labelling (M §10.5). No new field or format.
- **Retention:** nothing new is retained; no destructive boundary changes.

**Register row (proposed; number provisional, S-46).** This is drafted for the next G2 workplan revision, not applied
here. Term (3) is a new S2 mechanism, and the register's §5.6 makes every built behaviour name its row, so a row is
owed. Recommended: one row for all of A21, so its activation and terms bind in one place.

| Catalogue § | Proposed disposition | Realizes Manual § | Evidence and real-owner acceptance owed | Bounded effect |
|---|---|---|---|---|
| §5.5 A21 terms (1)-(3); §19.2, §19.3, §19.5 first paragraph, §20.2 (S-46, A21) | **ACCEPT, proposed register application of A21 once accepted.** *Lifecycle:* proposed with A21; applied at the next G2 revision only after A21's acceptance, binding every build from then; SC-G2 stays open, failing closed, until A21 is built (SD-302). In `valid(s)`, when no member of `ACC(s)` acts and one of terms (1)-(3) holds (they are disjoint by kind and mode), one `P` member `j₀` joins the disjunction, with kinds and evidence binding, gates under A19's mode rule, and gates empty under term (3). When a member acts, `j₀` is absent and validity is the full ordinary §5.5 equation. Term (3) reads standing counting status records and equivalences' `base` only (bridging by §19.3's applicability walk with `base > F` hops), never `reconstruction_status`; S3 views and enactment conditions keep reading that status. Both its exact-triple record and its bridged records meet §19.3's scope-interval, pre-record source-occurrence, per-unit scope and endpoint, counting and standing conditions. Its exact-triple record must hold across every loss boundary (`cont`), while withheld lower bridged records still count. Its minimum is `reconstruction_minimum`, else the §0.6 default, and none elsewhere. Its tenure clause applies `ACC`'s tenure term to every triple of `s`, with the own-enactment filter in a `/4` frame that starts the tenure: an adverse `ACCEPTANCE` blocks when in tenure or bound, a passing one only when it also acts (SD-308). In a new-tenure frame, as after its integration, an earlier tenure's adverse acceptance on another triple does not block; (d) keeps the exact-triple one. A standing adverse `ACCEPTANCE` or gate `REJECT` on the exact triple blocks. Term (2) is blocked by an acting, unsuperseded adverse consultation. The terms are disjoint. Schema-2 `ssds-rules/4` only. | §5.5, §19.2, §19.3, §19.5, §20.2 (A21) | the §6 cells and mutants, through real Admission, derivation and status consumers; cold and warm replay | SC-G2 (SD-125); SC-A21-1 (SD-306, SD-308); Q13 E-1 and E-4, Q14's reliance row, E-3 on `/4`, GR6's fixture half; S-5 row's "SC-G2's threshold stays its own amendment's" reconciled to "term (3)'s minimum is the cutover minimum" |

## 5. Populations: before and after

"Before" is today on every system. "After" is on the A21 route (schema-2 `/4`); on `/1`-`/3` and schema-1 `/4`
every row stays as "Before". Each row assumes every other term holds unless stated. For leg 2, "≥ min" means at
least the domain's cutover minimum (default `RECONSTRUCTED` for D1-D3, `PARTIAL` for D4). Rows L3, L4, X3 and N3
assume no other qualifying member of `ACC(s)` is current; with one, the ordinary equation gives the value (X9).

**Leg 1, `LEGACY(p)`.**

| # | Population | Before | After |
|---|---|---|---|
| L1 | exact current-tenure import, acting and current | `T` | `T` |
| L2 | current import, a required judgment kind missing | `F` | `F` |
| L3 | import withheld after a loss boundary | `F` | `F` |
| L4 | import superseded or under a standing blocking challenge | `F` | `F` |
| L5 | quarantined, or its triple revoked or blocked | `F` | `F` |
| L6 | never imported (E-1) | `F` | `P` |
| L7 | import names an older revision (GR6; A19 "stale") | `F` | `P` |
| L8 | import names another scope, or comes from an ended tenure (after rollback) | `F` | `P` |
| L9 | only an unqualified actor's import (not in `ACC`) | `F` | `P` |
| L10 | no import, a required judgment kind or evidence missing | `F` | `F` (R-2) |
| L11 | no import, blocking challenge on the triple, with a risk override | `F` | `P` |
| L12 | no import, an undisposed failing assessment about it | `F` | `P` (capped at `P` anyway) |
| L13 | only a frame import of a pending enactment | `F` | `P` in the admitted state; in its own frame as L1 |
| L14 | only a frame import of an abandoned or replaced enactment | `F` | `P` |
| L15 | no import, but a status record of any value | `F` | `P` (term (1); term (3) does not apply) |

**Leg 3, `EXTERNAL`.**

| # | Population | Before | After |
|---|---|---|---|
| X1 | import acting and current | `T` | `T` |
| X2 | no import, no adverse consultation (E-3) | `F` | `P` |
| X3 | import whose consultation was mandatorily superseded, or signed by a compromised key | `F` | `F` |
| X4 | in `UNCLASSIFIED` mode; any `UNCLASSIFIED`-kind subject | `F` | `F` |
| X5 | no import, an acting unsuperseded adverse consultation of its current triple (`NOT_ACCEPTED` including `REPOSITORY_NOT_DECLARED`, `FORK`, `ROLLBACK`, `RETIRED`) | `F` | `F` (B2) |
| X6 | no import, only `UNQUALIFIED` consultations, or none | `F` | `P` |
| X7 | in `LEGACY(p)` mode, no import, an acting unsuperseded adverse consultation | `F` | `F`. Term (1) excludes `EXTERNAL`; revision 1 gave `P` |
| X8 | no import, an adverse consultation followed by an `ACCEPTED` re-consultation of the same triple | `F` | `F` (fails closed; an import gives `T`; owner confirmation asked, §7 item 11) |
| X9 | restored import: X3's import stays acting after its consultation's mandatory supersession, and a later `ACCEPTED` consultation supports a fresh, current import of the same triple | `T` | `T` (an acting member disables the fallback; `current(old) = F`, the fresh import gives `T`) |

**Notes on the `EXTERNAL` rows.**
- **X6 (RN1).** Only an adverse consultation may supersede a consultation (`authorize._supersession_authorized`). So
  revision 1's "since-superseded adverse consultations" case always has a later acting adverse consultation, which
  blocks under X5. That case is effectively empty and is dropped from X6.
- **X8 (RN1).** Term (2) reads *any* acting, unsuperseded adverse consultation of the current triple, not the latest
  consultation. An `ACCEPTED` re-consultation does not supersede an adverse one, so X8 stays `F` until an import gives
  `T`. The owner should see this as decided behaviour.
- **X7 (RN5), buildable through genesis.** GR29 refuses transitions into `EXTERNAL` in `LEGACY(p)` mode, but it does
  not govern genesis. `admission/genesis.py` `prepare_genesis` (l.412-416) and `genesis_violations` (l.240-241)
  restrict shadow modes to `LEGACY` or `UNGOVERNED` with no kind restriction, and a `/4` genesis is accepted on the
  fixture path (`admit_genesis` l.552, `fixture_ruleset`), as the existing `/4` fixtures use. `History.mode` keeps
  the explicit assignment, and `State.acceptance_kinds` gives an `EXTERNAL` subject in any mode but `UNCLASSIFIED`
  its imports alone. So X7 is constructed by declaring an external git pin at genesis with an explicit `LEGACY(p)`
  assignment, activating schema 2 on `/4`, and admitting an adverse consultation of its exact triple with no import.
  Every record admitted on schema 2 carries `schema: 2` (the tests' `at_schema`), or Admission refuses it
  `SCHEMA_UNSUPPORTED`. This is a forecast; its signed execution is owed at build (C2-13).

**Leg 2, reconstructed ancestor (`NATIVE` or `UNGOVERNED`).**

| # | Population | Before | After |
|---|---|---|---|
| R1 | `NATIVE`, never accepted in tenure, counting record ≥ min on the exact triple only (E-4) | `F` | `P` |
| R2 | `UNGOVERNED`, the same, in a domain whose policy names gates | `F` | `P` (R-5; under uniform R-2, `F`) |
| R3 | exact-triple record below min, or `OPAQUE` | `F` | `F` |
| R4 | bridged lower record: exact `RECONSTRUCTED` with an older `PARTIAL` bridged by an acting, unvetoed equivalence (P1a), whether `g` is valid or not | `F` | `F`, and it never rises when `g` fails |
| R5 | bridged lower record whose only hop is acting and unvetoed but not current (stale basis) | `F` | `F` (accepted fail-closed overreach of (B)) |
| R6 | unbridged lower record: its revision is meaning-changed, or its only hop is vetoed, superseded or revoked (`base = F`) | `F` | `P` |
| R7 | carry-only, monotone case (P1b): no record on the exact triple, a record ≥ min carried by a current equivalence | `F` | `F` ((a) fails) |
| R8 | fenced changed cutover subject on the returned bytes; the cutover's record names them; the carrier's prospective passing acceptance is bound to the tenure and acts (A13; P3, P4) | `F` | `F` ((c): bound and acting) |
| R9 | `NATIVE` subject with an acting passing acceptance in its tenure, later edited, with a fresh exact-triple status record ≥ min | `F` | `F` ((c); early cutoff kept) |
| R10 | a passing frame `ACCEPTANCE` of `s` admitted in its tenure, its enactment pending or abandoned, e.g. a cutover carrier's prospective acceptance of an `UNGOVERNED` `s` | `F` | `P` in the admitted state (it does not act, SD-308); in its own frame and once its enactment integrates it acts, so the fallback is off and the value is the full ordinary equation (`T` when all is `T`, `P` where an ordinary factor caps it, `F` with a required gate missing) |
| R10a | R10 with an adverse frame `ACCEPTANCE` instead | `F` | `F` in the admitted state, in its own frame and after its own integration (adverse: the literal in-tenure test). After another enactment starts a new tenure of `s`, and in such an enactment's frame, it meets no `ten` and does not block through (c) |
| R11 | standing adverse `ACCEPTANCE` on the exact triple from before `τ(s)`, or a standing gate `REJECT` there | `F` | `F` ((d)) |
| R12 | only an investigator's or agent's status record (not counting) | `F` | `F` |
| R13 | a domain with no minimum (no policy key, not D1-D4) | `F` | `F` |
| R14 | explicit policy `reconstruction_minimum = OPAQUE`, any counting exact record | `F` | `P` (the policy's choice, SD-228) |
| R15 | R1, then a passing `ACCEPTANCE` admitted with a required gate still missing | `F` | `P` before the acceptance; `F` after it, by ordinary `NATIVE` validity, since (c) now fails and the gate binds |
| R16 | R1's exact-triple record admitted before a recorded loss boundary, not requalified or attested (P5) | `F` | `F` ((a) fails on `cont`; §19.3's status is `OPAQUE`). Once requalified or attested: `P` |
| R17 | R1, plus a lower bridged record withheld by a loss boundary | `F` | `F` ((b) counts withheld records). §19.3 would read the higher status here, so this is an accepted fail-closed overreach, like R5 |
| R18 | a cutover frame of `s` (a new tenure in `ACC`'s prospective sense), (a), (b) and (d) holding there, no acceptance of that enactment, and an acting `ADMITTED` passing acceptance of `s` from its pre-cutover tenure | `F` | `P` in that frame ((c)'s own-enactment filter excludes the old acceptance); reusing the admitted `τ(s)` would give `F` |

**Controls and consumers.**

| # | Population | Before | After |
|---|---|---|---|
| N1 | `NATIVE`, accepted, all terms | `T` | `T` |
| N2 | `NATIVE`, no acceptance, no status record | `F` | `F` |
| N3 | `NATIVE`, acceptance not current (superseded, withheld, run-excluded), no other current one | `F` | `F` |
| N4 | `NATIVE` consumer acceptance relying on L6, X2 or R1 | refused `STALE_BASIS` | admitted, `current = P`; its subject `P` |
| N5 | `NATIVE` consumer acceptance relying on L3, X3, X5 or R4 | refused `STALE_BASIS` | refused `STALE_BASIS` |

**Rollback and loss differ by design (L8 against L3).** A version rollback ends the tenure (M §19.7), so the old
import leaves `ACC` and the subject is in the never-imported state: `P`. A loss boundary keeps the import in `ACC`,
acting but withheld (`base = F`): `F`. The loss is an adverse fact about an existing import, which SD-297 Q3
requires to keep restricting. A rollback asserts nothing about the content's acceptance; a fresh import is still
needed for `T`, and the old one never revives.

## 6. What changes at build

**Production.**
- `derivation/support.py` `_valid`: replace the early `return F` on an empty `ACC`. Add one `P` term when no member of
  `ACC` acts, one `prov` term holds (the terms are disjoint), and A21 is active (reuse `a19(state)`'s activation).
  `R` and `qual` are kept, and the gates are dropped under term (3). When a member acts, the join is unchanged.
- Term (2) reads the acting, unsuperseded adverse consultations of the current triple (`ADVERSE_CONSULTATION`,
  `admission/authorize.py`).
- Term (3) needs a new S0/S1 helper beside `reconstruction_status`, reusing its record-standing, counting,
  scope-interval, pre-record source-occurrence and per-unit scope/endpoint conditions for both (a) and (b), with
  `Support.base(q) > F` in place of `current(q) == T`. Its `cont` test applies to (a)'s exact-triple record only,
  not to (b)'s lower records (RB1). It must never call `reconstruction_status` from S2; the inspector's reader
  (`interface/operations.py`) and the cutover conditions keep calling it.
- Term (3)(c) reuses `Support.counts_for_tenure` for `ten(j)` on every triple of `s` (its prospective branch in a
  `/4` frame that starts the tenure), adding `State.acts` for passing acceptances only.
- No static-graph edge, Admission code, schema or record changes.

**Pins, legs 1 and 3.** These were sample-verified by the same-family check's mutant run. **`F` → `P`:**
- `test_a19_legacy_approvals`: l.92, 121 (`STALE_BASIS` → admitted at `P`), 141, 149, 185, 224, 249 and 286. Their
  messages, and one test name, change.
- `test_phase_g_7bii_consumers` l.136 and `test_phase_g_7biii_unit` l.856, plus T18's docstring.

**Unchanged:**
- `test_a19_legacy_approvals`: l.385, 393, 404, 410-411, 518, 556, 598, 610 and 633;
- `test_gate_lift_l8g` l.547;
- the `/1` characterizations E-2 and F-Q13-E2 (`test_gate_lift_l9g_group7`) and E-3 (`test_phase_g_step8c_ii`),
  frozen under R-3; their docstrings change.

**Pins, leg 2.** Static reading only; leg 2 was never mutated.
- *Fence fixture.* `test_phase_g_7biv_fence`'s pins at l.62 and l.217 are unaffected. Probe P4 showed that its
  fixture is not on the A21 route (`a19(state)` is false), and that (c) would fail there anyway (the carrier's
  passing acceptance is bound and acts).
- *Modules to run.* The seven `/4` modules that record status proposals may pin an `UNGOVERNED` or `NATIVE`
  pre-cutover subject at `F`: `test_a19_legacy_approvals`, `test_phase_g_7bi_consumers`,
  `test_phase_g_7bii_consumers`, `test_phase_g_7biii_unit`, `test_phase_g_7biv_fence`,
  `test_phase_g_7biv_recutover` and `test_gate_lift_l9g_round2`. Not all run schema 2: `test_phase_g_7biv_fence`'s
  fixture and `test_phase_g_7biv_recutover`'s `Recut` composition are schema 1 (`a19` false), so A21 does not reach
  them there; the build marks which modules run schema 2. A subject with a bound, acting prospective acceptance
  keeps its value. One with only a pending or abandoned one, or none, becomes `P` in the admitted state (R1,
  R2, R10). The build runs these modules and lists any pin that moves. Every pin change in this section is a
  forecast until then.

**New cells, legs 1 and 3** (unchanged from revision 1, plus X7 and X9):
- E-1 on `/4`: L6 and N4, the status view "provisional", contrasts L3, L4 and N5.
- L13 and L14 frame imports, with their `/4` admissibility.
- E-3 on `/4`: X1-X9. X7 is mandatory, through the genesis route (C2-13). X9 asserts that the old import acts and is
  not current, that the fresh import is current, and that the subject is `T`.
- GR6's L7.
- Frozen and schema-1 contrasts; cold and warm replay.

**New cells, leg 2** (E-4), each through real Admission, derivation and the status consumer on schema-2 `/4`:
- **C2-1:** R1 for D3 and D4 (`RECONSTRUCTED` and `PARTIAL` minimums), with N4's consumer admitted at `P`. Its D3
  negative: a D3 subject whose only exact-triple record is `PARTIAL`, every other term holding, gives `F` (M-min).
- **C2-2:** R2, an `UNGOVERNED` subject in a gated domain.
- **C2-3:** R3, R12, R13 and R14.
- **C2-4:** P1a as a signed history: R4 is `F` with `g` valid, and still `F` after a blocking challenge makes `g`
  invalid. **The threshold must exceed the lower record (RN8).** P1a used a D4 subject (minimum `PARTIAL`) with a
  `PARTIAL` lower record, where (b) holds either way and M-currency survives. So C2-4 uses one of:
  - a D3 subject (minimum `RECONSTRUCTED`), with a D3 or D4 governing subject `g`. A D1 or D2 `g` needs a revision
    assessment to be valid;
  - an explicit policy minimum `RECONSTRUCTED`;
  - an `OPAQUE` lower record.

  The cell asserts that the lower record is below the minimum, and that the hop's `base` stays above `F` after
  its currency drops, so the record stays bridged.
- **C2-5:** R5, a non-current but acting hop gives `F`. It asserts that the lower record is below the minimum and
  that the hop's `base` is above `F` while its `current` is below `T`.
- **C2-6:** R6, an unbridged lower record (a vetoed hop; a meaning-changed revision) gives `P`.
- **C2-7:** R7, P1b's carry-only record ≥ min gives `F`, with `g` valid and with it invalid.
- **C2-8:** R8, a **new** fenced-carrier cell on a schema-2 `/4` fixture. The existing fence fixture is `/4` schema 1,
  with `a19` false (P4, and the recheck's P3 rerun). The cell first asserts P3's shape, with every term but (c)
  passing:
  - the cutover's counting `RECONSTRUCTED` record names the returned triple, so (a) holds and the returned exact
    status is at least the minimum; (b) and (d) hold;
  - the carrier's passing acceptance is admitted before `τ(s)`, binds the tenure and acts;
  - no other `ACCEPTANCE` of `s` is admitted at or after `τ(s)`.

  Only then does it assert `F`. M-bound needs exactly this shape to die.
- **C2-9:** R9, early cutoff, isolating M-tenure: a fresh exact-triple record at least the minimum, (b) and (d)
  holding, and the earlier passing acceptance admitted in the ongoing tenure and acting, so only (c) fails.
- **C2-10:** SD-308's states, each with (a), (b) and (d) holding:
  - pending: R10's passing frame acceptance gives `P` in the admitted state;
  - abandoned: the same after its enactment is abandoned or replaced;
  - own frame and enacted: in the frame of its own enactment, and once that enactment integrates, the acceptance
    acts, so the fallback is off. The cell asserts that `j₀` is absent and that the value equals the ordinary
    equation, with three controls: `T` (the natural carrier configuration), `P` (a required gate whose only eligible
    decision is `QUALIFIED`, `Support.gterm`, as `test_support.py` `GateTerm` asserts for an ordinary acceptance; on
    `/4` the domain policy must name `gate_holders`, or the eligible set is empty and the term `F`, and the cell
    asserts that the eligible set is exactly that decision, asserts that decision's currency `T` separately so a
    stale singleton cannot stand in for the gate cap, and asserts every other factor is `T`; the `P` and `F` controls
    use a domain-required subject gate, not the carrier item's discharge gates, which catalogue §10.4 and
    `items.py::_subject_term_parts` bind to the item; `test_gate_slice2b.py::Native.test_g01q_supports_provisionally_and_never_discharges`
    is a signed schema-2 frame control for a `QUALIFIED` decision) and `F` (a required gate
    missing, as in R15). That acceptance is in `ACC(s)`, so these check the ordinary
    equation only and do not isolate (c). In the
    enacted state, (c) is isolated by a passing acceptance of `s` that acts but is not in `ACC(s)`, such as an
    `ADMITTED` one on an older triple admitted in the new tenure (R9's shape), asserting `F`. In the own cutover
    frame a frame acceptance must name the frame's current triple (`authorize._acceptance_target`,
    `AUTH_TARGET_NOT_CURRENT`), and an `ADMITTED` one on another triple meets no `ten` there (R18). So the own
    frame is covered by the acting test, and (c)'s passing-acting branch by C2-9;
  - adverse: R10a's pending adverse frame acceptance gives `F` in the admitted state. It is on another triple of `s`
    (for example the triple of a carrier that changes `s`'s bytes), so that (d), which reads `stands⁻` without an
    acting test, does not catch it; the cell asserts the triples differ;
  - new-tenure frame (R18), mandatory: a schema-2 `/4` fixture in which `s` (`LEGACY` or `UNGOVERNED`) has an
    `ADMITTED` passing `ACCEPTANCE` admitted in its current tenure, followed by a proposal, a carrier and the
    cutover record. In the cutover frame the cell first asserts `prospective_tenure`, that the frame's
    `State.tenure` is at or below the acceptance's position, that the acceptance acts, and that (a), (b) and (d)
    hold there; it then checks `P`. Fixture route: `test_a18_edges.py` `Tenure`'s `SchemaTwo`+`Recut` composition,
    with `acceptance('s1')` (a passing `ACCEPTANCE`, not `Tenure`'s `legacy=True` import, which (c) does not read)
    admitted before `proposal()`, `prepare()` and the cutover record, evaluated in that cutover frame before any
    acceptance of its enactment (not `first()`, which admits `j1` and integrates). The revision 5b check probed this
    with the pre-A21 owners: `a19`, `LEGACY` to `NATIVE`, `prospective_tenure` true, frame `τ` 0 at or below the
    acceptance's position 5, `acts` true, `counts_for_tenure` false, `ACC` empty; (a) and (b) in the frame are not yet
    shown. A forecast; its signed execution, with (a), (b), no acting `ACC` member and every other factor needed for
    `P`, is owed at build.
- **C2-11:** R11, a pre-tenure adverse `ACCEPTANCE`, and a gate `REJECT`.
- **C2-12:** R15, an acceptance without its gate lowers `P` to `F`.
- **C2-13:** X7 and L15, the disjointness of the terms. X7 is built by the genesis route (§5 notes): a `/4` fixture
  genesis declaring an `EXTERNAL` unit with a git pin and an explicit `LEGACY(p)` assignment, schema 2 activated,
  and an adverse consultation of its exact triple admitted with no import. Before checking `F`, it asserts through
  the real owners that `History.mode` is `LEGACY`, `State.acceptance_kinds` is the import kind alone, `ACC` is
  empty and the adverse consultation acts unsuperseded. A forecast; its signed execution is owed at build.
- **C2-14:** frozen `/1`-`/3` and schema-1 `/4` keep `F`; cold and warm replay agree; the static support graph is
  unchanged.
- **C2-15:** R16 and R17 across a `LEDGER_LOSS`. Each asserts its shape before checking `F`.
  - R16 isolates M-cont: the only exact-triple record at least the minimum is pre-loss and withheld, no other is
    held, and no lower record is bridged. It gives `F`, then `P` once requalified or attested. Its contrast asserts
    that §19.3's status is `OPAQUE`.
  - R17 isolates M-withheld: a held exact-triple record at least the minimum (post-loss or attested), plus an
    independently withheld lower record below the minimum that is bridgeable (on the exact triple, from another
    author, or through hops admitted after the loss; recheck RRN2). It keeps `F`.

**Mutants, leg 2** (each with the cell that kills it):

| Mutant | Change | Killed by |
|---|---|---|
| M-tenure | drop (c) | C2-9 (isolated) and C2-8 (fence: `P` instead of `F`) |
| M-bound | (c) without "or bound to `τ(s)`" | C2-8 alone (the carrier's acceptance precedes `τ(s)`) |
| M-currency | bridge through `current(q) = T` instead of `base(q) > F` | C2-4 (after `g` fails the lower record unbridges: `P`) and C2-5 |
| M-status | test `reconstruction_status ≥ min` instead of (a) and (b) | C2-4 (`P` after `g` fails) |
| M-exact | drop (a) | C2-7 (a carried record ≥ min alone gives `P`) |
| M-flat | B-flat instead of (b) | C2-6 (an unbridged lower record keeps `F`) |
| M-gates | keep the gates under term (3) | C2-2 |
| M-reject | drop (d)'s gate `REJECT` | C2-11 |
| M-min | a fixed `PARTIAL` threshold | C2-1's D3 negative (a `PARTIAL` record gives `P`) |
| M-overlap | term (1) without the `EXTERNAL` exclusion | C2-13 (X7: `P` instead of `F`) |
| M-cont | drop `cont` from (a) | C2-15 (R16: `P` instead of `F` after the loss) |
| M-withheld | (b) skips withheld lower records | C2-15 (R17: `P` instead of `F`) |
| M-literal | (c) counting passing acceptances whether or not they act | C2-10 pending and abandoned (`F` instead of `P`) |
| M-adverse-acting | (c) counting adverse acceptances only when they act | C2-10 adverse (`P` instead of `F`) |
| M-ordinal | (c) reading the admitted `τ(s)` in a frame that starts a new tenure, instead of the own-enactment filter | C2-10 new-tenure frame (`F` instead of `P`) |

**Mutants, legs 1 and 3** (as revision 1): each `prov` term, the acting-versus-membership key, term (2)'s
adverse-consultation clause, the `UNCLASSIFIED` exclusion, R-2, the activation.

**Cache.** Derived values change on `/4` histories, so `history.DERIVATION_VERSION` is bumped (A19 took `/31`). The
seven version pins move: `test_gate_core_slice2` l.57, `test_sd264_ordinary_deltas` l.170, `test_a18_binding` l.24,
`test_gate_slice2b_g14_g15` l.51, `test_phase_g_7biv_replay` l.80, `test_phase_g_7biii_replay` l.45 and
`test_gate_lift_l7b` l.368. The number is assigned at build, in order with the `REREVIEW` build. Old gate cores keep
their recorded version.

**Register.** S-46 (§4) at the next G2 revision.

**Hand-back and plan text.**
- Hand-back: §3 SC-G2 and SC-A21-1, the HB5 entry, S1.
- Q13's E-1, E-3 and E-4 rows; Q14 line 218.
- Phase G plan GR6 ("today the derived value is `F`").
- Gate-lift plan l.13 and 7302 (SD-125's amendment).

**Real ledger.** `ssdp-shadow-3` runs on `/1`-`/3` (Q50, N10). Under R-3, GR6 there stays `F` until a `/3`-to-`/4`
transition exists, which has no owner yet (SD-303).

## 7. Open sub-questions, each with a recommendation

1. **Threshold** (A11 §5 leaves it to this amendment; SD-306 says "the minimum status"). The domain's cutover
   minimum (M §0.6; `reconstruction_minimum` overrides, SD-228), with no reconstructed ancestor in a domain that has
   none. Recommend yes.
2. **R-5,** leg 2's gates empty and a standing gate `REJECT` blocking. A stakeholder question: it is a gate
   exception with a standing-reject guard. Recommend yes. The cross-family checker (Sol) also favors it for the
   pre-acceptance population, with required kinds retained as R-2 specifies. The alternative is uniform R-2, under
   which leg 2 is inert for gated `UNGOVERNED` subjects and needs gates before acceptance for `NATIVE` ones.

   **2b. R-5b (RN6),** extending R-5 to required judgment kinds under term (3): read them as empty, with a standing
   adverse judgment of a required kind on the exact triple blocking.
   - *Without it,* leg 2 is inert for `UNGOVERNED` subjects in any domain whose policy names required kinds.
   - *With it,* term (3) departs further from A19's treatment of `LEGACY`, which keeps required kinds binding.

   Recommend leaving required kinds binding (no R-5b) unless a policy in use names required kinds for a domain with
   `UNGOVERNED` subjects. Whether one does is not examined. R-5b would enlarge the population, so if chosen it needs
   its own affirmative stakeholder decision; accepting R-5 does not accept it.
3. **R-1, R-2 and R-4:** confirm. Recommend yes.
4. **R-6, the tenure clause (c): decided by SD-308 (record item 160), the narrowed reading.** No longer open.
   Passing acceptances count only where they act; adverse ones keep the literal in-tenure or bound test; `ten(j)`
   uses the own-enactment filter in a `/4` frame that starts the tenure, for every triple of `s`; A13's fenced
   subject stays `F`; no §5.2 exception (§2 R-6). C2-10, M-literal, M-adverse-acting and M-ordinal pin it.
5. **R-3,** `/4` schema 2 only. `/1`-`/3` and the real ledger keep `F` as a known limitation, with cutover to `/4` as
   the remedy, as SD-267 and SD-300 did. Recommend yes.
6. **Kinds:**
   - term (1): every `LEGACY(p)` kind but `EXTERNAL` and `UNCLASSIFIED`;
   - term (3): every `NATIVE` or `UNGOVERNED` kind but those two, with domains lacking a minimum excluded.

   Recommend yes.
7. **Term (2)'s adverse-consultation clause.** Recommend yes, on SD-297 Q3.
8. **Discharge** of an A21 `P` stays as M §10.4/§10.5 say. Recommend no change.
9. **Inspectability default** (§4). Recommend yes.
10. **Register:** one S-46 row for all of A21 (number provisional). Recommend yes.
11. **X8, for the §20.2 owner to confirm.** Term (2) reads any acting, unsuperseded adverse consultation, so an earlier
    adverse consultation keeps the fallback off after a later `ACCEPTED` consultation alone, until an import gives
    `T`. This is the conservative reading of "unless an adverse consultation … acts unsuperseded". Recommend
    confirming it; the alternative (only the latest consultation counts) would need an owner decision on which
    consultation is latest.

## 8. Not examined

- **The mechanism was never built.** No mutant of leg 2 was run, so its §6 pins are static and the build must run
  the listed modules.
- **Revisions 3 and 4 ran nothing.** R16 rests on the recheck's probe P5 (an exact-triple `RECONSTRUCTED` record
  after `recovery()`: `cont` `False`, §19.3's status `OPAQUE`). The policies' required kinds (RN6) are not examined.
  Revisions 4 and 5 read X7's genesis route, the `counts_for_tenure`/`acts` reading behind SD-308's (c), X9 and
  R18's cutover-frame route from source only. The revision 4 same-family check probed them with the pre-A21 owners
  (`scratch-l9-2026-11-20/A21-REV4-CHECK-CLAUDE.md`, notes 4 and CB2). Not examined: (a) and (b) end to end in a
  cutover frame, and whether a schema-2 `Recut`-style composition exists for C2-10's new-tenure cell.
- **The only author run is P4.** It was uncommitted and removed afterwards. It read the fenced state of
  `test_phase_g_7biv_fence`'s fixture: `s1` `NATIVE`, `τ = 10`; one `ACCEPTANCE` on `s1`, the carrier's, at position
  8, `binds_tenure` true, `acts` true, `PASS`; `a19(state)` false.
- **Not checked:**
  - the `/4` admissibility of frame imports and of a frame `ACCEPTANCE` on an `UNGOVERNED` subject outside a cutover;
  - whether any policy in use sets gates or required kinds for `UNGOVERNED` domains;
  - the clamp fail-open of (C), argued only;
  - brief and gate-core rendering of an A21 `P`;
  - Dispatcher scheduling;
  - PEM `UNGOVERNED` publications (not in `ACC`; term (3) could reach their subject only with a counting status
    record);
  - §16.11.
