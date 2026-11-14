**NO-PASS (bounded).** N1 is substantively closed in all three modes, but one material finding remains. The legacy fail-closed boundary is keyed on whether *some* exact-scope unit exists, not on the restored subject being absent. That leaves one case neither refused nor qualified.

## N1: closed

- **Contract.** Line 23 now has a rule for restoration from absence. The returned scope must be covered by one effective source in the prior structure, and the restored subject takes that source's full current mode, including the exact protocol or ruleset token. The rule says this is a restoration under §7.6 even though the identifier is absent at the head, which matches `structural.py:198-202`. It also says that neither the first-declaration default nor a historical mode entry can replace the source's mode.
- **Legacy.** Line 23 states the direct route is unqualified, fails closed with `ENACTMENT_MISSING`, and is not satisfied by the part-based route. That uses an existing Admission code (`engine.py:2255`, `checks.py:45`).
- **Build obligations.** Item 5 (line 55) has a from-absence case for each source mode:
  - **NATIVE:** the subject's former mode or the genesis default differs from the source's mode. It checks preview, final Y and replay, refuses the old proof alone, and admits with a fresh acceptance that relies on the current parent's ACC.
  - **UNGOVERNED:** the same checks, plus a fresh domain-acceptor approval, with ACC empty.
  - **LEGACY(p):** a real lifecycle attempt with no release appended, a separately submitted integration refused with `ENACTMENT_MISSING`, and refusal of an old release, the enclosing source's release, or a judgment alone.
  - Item 5 also requires a real admitted removal rather than a seeded absence. Item 3 (line 53) carries a matching fixture.
- **Requirements you asked about:** full mode is met for the single-source case, tenure and acceptance are met, and exact-scope fail-closed is met for the configuration item 5 builds.

## Remaining material finding

**N2. A legacy restoration from absence where a *different* unit has an exactly equal region is neither refused nor qualified.**
- Line 23 fails closed only when there is "no exact effective unit to name in the R157 release". Item 5 sets up the refusal by removing "every exact effective scope unit that could name the release".
- But the use test in line 17 compares only "equality of their region unions" on the integrating tree. Suppose another ordinary unit B, under the same legacy source, resolves to A's returned region (for example, A returns as a composite whose only part is B). Read literally, a fresh release naming B satisfies line 15 at `k-1` and line 17 at use. Absent A would then be restored directly from absence, which the code counts at `structural.py:200`.
- This is not the part-based route, which redeclares A itself as a part. It is not the enclosing-source case item 5 refuses either. Item 5 removes this configuration rather than testing it, so the built predicate could admit an unqualified direct path that the draft says does not exist.
- **Repair, either of these:**
  - Key the L8i refusal on identity. Any legacy restoration of A, where neither A nor a source in its `renamed_from` lineage is an effective part at `k-1`, fails with `ENACTMENT_MISSING` whatever other units' regions are. Add a substitute-unit B discriminator to item 5.
  - Or explicitly qualify the substitute route and add its own positive and negative cases.

## Bounded notes (not material)

1. **Owner of the deferral.** Line 23 sends the missing realization to "the release scope owner", but line 9 makes L8i the release-writer owner, so the routing is circular. Name the receiving owner or cycle. Also say whether leaving this case unreachable narrows §19.4 (lines 1244-1246); if it does, it goes to the stakeholder, as the prior repair asked.
2. **Restoration from absence with no source or several sources.** Line 23 covers only "one effective subject". It never states the refusal for an uncovered or mixed-source returned scope. Line 25's mixed-mode refusal is written for first declarations, and line 23 excludes the default. State the refusal and add a case.

## Checked vs unexecuted

- **Checked (static reads only, Read/Glob/Grep in this archive):**
  - the full draft;
  - the prior verdict `L8I-DETAILING-RECHECK-FE05F254-CLAUDE.md`;
  - Manual §19.4 (`ssds-8.0-architecture.md:1242-1248`);
  - `structural.py:170-224`;
  - grep hits for `ENACTMENT_MISSING` and `former_subjects` (`history.py:268`).
- **Not verified:**
  - **The candidate's SHA-256** (`b23525e5…`) and the checkout revision `de5dbfae…`: I couldn't compute them without a shell, so the file's identity is assumed.
  - **Other authority, not reread:** SD-191, SD-194–196, R157, §7.6, `schema.py`, `resolve.py`, `view.py` and `frames.py`. I relied on the prior verdict's citations for these.
  - **Structural feasibility of N2's configuration** (a composite whose region equals its only part's) was inferred from the draft's predicates, not confirmed against the overlap and ownership code.
  - **The diagnostic logs under `/tmp/ssds-l8i-20261113/`** are outside this checkout, so they count as reported evidence, not mine.
- **Not run:** nothing was executed. All the build-boundary checks remain owed:
  - the item 1–5 cases, including the from-absence and N2 cases;
  - Dispatcher not-due checks and forced Admission refusals;
  - the positive release-plus-promotion on `ssds-rules/2`;
  - replay and checkpoint parity.
- **Out of scope:** this review does not imply qualification of the implementation or production, stakeholder acceptance, real ledgers, or upgrades of existing ledgers.
