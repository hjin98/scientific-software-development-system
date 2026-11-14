# L8j Claude whole detailing review — 11c51862

**Verdict: NO-PASS** for the L8j detailing draft, as a detailing review only. The draft's direction is mostly sound. But four points are still open or stated wrongly, and each one changes the minimum status a subject gets. Two need a real design decision. Two are failures to name existing owners or follow existing rules.

**Scope and limits.** I read the draft, gate-lift plan §4.10 and R155/R156, A11 (§4.4, §4.6, §§6–8), the S-5 register row, catalogue §§4.4 and 19.3–19.4, and the relevant code in `admission/` and `derivation/`. With Read/Glob/Grep only, I could not compute the SHA-256, so the hash is **unverified**. The Manual isn't in the archive, so the citations of §27.1, §3.5 and §23.6 are checked only through A11 and the catalogue. I made no edits and used no ledgers or other repositories.

## Blockers

### B1. A scope that changes and then returns: needs a design decision
The draft says an equal triple matches directly within an uninterrupted scope. But when a subject's scope changes and then comes back, it requires a fresh recording. Two problems:
- **It reads one A11 sentence two ways.** A11 §4.4 says "Any other change of revision, **and** any change of scope, returns the status to OPAQUE until it is recorded again." The draft lets a revision that returns (r1→r2→r1) apply directly, but not a scope that returns. A11 also says plainly that "A record applies to the triple it names". And A11 §6 argues for keeping status when a subject returns.
- **The "uninterrupted scope" interval has no existing owner.** It is not the existing tenure owner (`state.py:726`, keyed on scope_id, kind and mode): the draft lets a mode change through, adds missing/demoted subjects, and is silent on a kind or domain change under the same scope. Catalogue §19.4's "an old acceptance cannot become current again" applies to acceptances; A11 did not extend it to status.

Either reading can be defended, so this must go to Stage S under the draft's own stop rule rather than be stated as settled.

### B2. Which unit sets the per-unit test compares: needs a design decision
The draft says to "compare the unit-ID sets", but never says what happens when a unit exists on only one side. Example that breaks it:
1. A record is made on (S, sc, r1).
2. A byte-preserving refinement adds part P. The triple stays the same, since `rev` hashes content plus declarations, not the partition (`view.py:294-355`).
3. S and P are then edited, each with its own EDITORIAL hop.

Anchored to the record's original member vector, P has no recorded revision, so the result is OPAQUE. But A11's test only covers "every unit whose revision differs", and S's own hop already covers P's bytes. The draft also leaves open whether the comparison is anchored to the record's admission or walks forward through equal triples. Failing closed (one-sided unit means OPAQUE) or ignoring one-sided units are both material choices. A11 doesn't decide between them.

### B3. "Same-scope" for equivalences: wrong claim about an owner, and no method given (implementation, possibly a design decision)
- The draft says equivalence admission's general scope enforcement "stays with its existing owner". **I found no such owner.** The `EQUIVALENCE` target is `{unit, from, to, class}` with no scope (`schema.py:155`). Step 2 only checks that each `(unit, rev)` pair existed (`checks.py:341-374`, `engine.py:1218-1222`). The rule exists only as catalogue §19.4 text.
- So "verify endpoint scopes, every intermediate endpoint" has no defined method. A revision carries no scope, and the same revision can occur under several scopes in history. This is the same ambiguity as the historical member vectors, and the draft needs to state the same answer (e.g. every historical occurrence must be under the one scope, or fail). Otherwise multi-hop carry (A11 item 7) is either unsound or impossible.

### B4. When a record "stands" is not fully specified (implementation, plus one decision)
Under a minimum, dropping a low record *raises* the status, so every exclusion is permissive in effect. The draft leaves these open:
- **Continuity.** "Continuity floor for permissive status support" is ambiguous. Existing code requires continuity for permissive records (`judgment.py:79`, `support.py:48`) but not for adverse ones (`stands_adverse`, `judgment.py:82-95`). The consistent reading is that a record that lost continuity may lower the minimum but never raise it. The draft must say so.
- **Compromised human keys: needs a decision.** The draft covers key retirement only. The code is split: L8i's release honours `compromised_humans` (`legacy_release.py:125`, `trust.py:35`, "release applicability only"), while acceptances ignore it.
- **Which "upheld" check.** `state.upheld` (`state.py:939`) and `Judgments.upheld` (`judgment.py:97`, which also requires continuity and an uncontested adjudication) differ. The draft must name one.
- **The proposal's own basis.** `RECONSTRUCTION_PROPOSAL` is an S2 node (`support.py:32`). `base()` would treat an open blocking challenge as removing the record (the BLOCKED status), which contradicts both the draft and A11. The draft must say that counting does not read S2 `current`/`base` for the proposal itself, and whether a stale basis matters.

## Challenges I tried that did not break the draft

- **Policy read at the evaluated state, versus at signing.** Not falsified. It matches the existing owners: `Support.acceptances` → `qualified`, and `eligible_gate_decisions` (`support.py:350, 481`) both read `s.policy` in the evaluated state. That includes the gate-term minimum A11 itself cites. Two things to disclose:
  - Removing a designated human who wrote a *low* record raises the status.
  - L8i chose the opposite: it checks qualification at the position just before the record (`legacy_release.py:128-129`).
- **Replacing your own record on the same triple.** It is forced by the existing owner: `supersession_target` requires the exact same target (`judgment.py:905`), and `authorize.py:374-378` enforces it. Without replacement, A11 item 6 ("own supersession raises it") cannot be reached. However, "reuse the bounded historical evidence of the proposal it replaces" is new rule text with no A11 anchor. It is unspecified when a replacement supersedes two records, supersedes a replacement (chains), or is made while the old triple is current again.
- **Historical member vectors and repeated triples.** "Every vector or no carry" is a sound fail-closed rule, apart from B2.
- **Provisional (P) hops.** A11 says "current, unvetoed", while catalogue §4.4 treats currency as three-valued (F/P/T). Requiring T matches PEM's reach (`pem.py:828`) and fails closed. The draft should decide this, not leave it as "qualify".
- **Vetoes.** These come from the S2 veto owner, which already composes paths in both directions (`judgment.py:200-209`). OK.
- **Shadow boundary.** F1 refuses the kind, triples are admitted only in the admitted frame, `_ACCEPTED` stays `{units}` until L8j (`engine.py:1825`), and an Investigator record is admitted but never counts (roles `roles.py:26`, `qualified` non-ACCEPTANCE path). Consistent with R155.

## Minor points
- `38f75696…))` in the draft has an unbalanced backtick.
- No refusal code is named for a part or reserved-unit target.
- Revision 162's header names L8i, not L8j. The plan's L8j row (`:4823`) waits on L8e and C36, both satisfied.

## What it takes to pass
- **Stakeholder or Stage S decisions:** B1, B2, and the compromised-key part of B4.
- **Draft fixes before re-check:** B3, the rest of B4, the replacement-inheritance rule, and the P-vs-T choice.
