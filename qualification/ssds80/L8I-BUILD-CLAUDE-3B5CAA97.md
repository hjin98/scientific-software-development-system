# Claude L8i implementation review — 3b5caa97

**Bounded PASS.** This covers only the descendant repair. I read the code statically and executed nothing.

**What I read:** `descendant-repair.diff`; `legacy_release.py` (all of it); the structure owner (`content/structure.py:88-166`); the view owner (`content/view.py:150-365`); `enactment.py`; detailing draft lines 15–25; and the integration test at `test_gate_lift_l8i_integration.py:334-425`.

### Does the repair close the Codex finding?
Yes.
- `_Approval.descendants` is set when the release is bound (`legacy_release.py:85`), from the prefix through k-1.
- It is compared again at every admitted position from k onward (`_same_at`, `:141-143`). That check also runs inside the carried path (`:205`).
- It is compared on both the held structure and the final-Y structure in `_exact_subject_scope` (`:150-152`).
- So if governed descendant B is deleted, whether at an intervening position or in final Y, `(B, A)` disappears from the tuple and applicability fails. A's unchanged region no longer satisfies the release on its own.

### Does it wrongly bind bytes?
No. Each tuple entry is just a unit ID and its declared `part_of`. It holds no regions, offsets, content IDs or revisions. Edits inside or above the scope still get through, as draft line 15 requires.

### Does it block the one intended routing switch?
No.
- `is_member_of` uses `ancestors()`, which leaves out the unit itself (`structure.py:132-143`). So whatever A's promotion changes in A's own `subject`/`part_of` declaration never enters the tuple.
- Promotion changes a part's governing subject (`subj()`, from P to A) but not its `part_of`. The tuple is therefore identical before and after.
- The routing checks themselves are unchanged: P before, A after (`:172-173`, `:209`).
- The paired positive (`:369-397`) keeps `u` with PROMOTED, publishes with the release, and asserts the carried release is still eligible after promotion. That covers both the direct and carried uses of the new check.

### Over-binding
Adding, renaming or reparenting a descendant now fails closed. That matches the draft's rules on "different descendant routing" and "no lineage transfer" (lines 17 and 53). If a descendant becomes its own subject, the existing `region_owners` routing check already catches it.

### Non-blocking notes
1. **The test doesn't prove its own premise.** The deletion test (`:358-367`) checks the wait is exactly `("legacy release",)`, which is a good discriminator. But it never asserts that p's resolved region on final Y equals the held region. NESTED/PROMOTED come from `test_phase_f_step4c`, which isn't in this archive, so I couldn't confirm that `u` lies strictly inside `p` with no effect on `p`'s region. One added `region_union`/`regions` equality assertion would make the test pin that down itself.
2. **Not all descendant changes are tested.** Only deletion in final Y is covered. Deletion at an intervening admitted position (the `_same_at` path), adding a descendant, reparenting one, and the carried-path negative have no tests. Line 53 lists "different descendant routing" as a discriminator, so these may still be owed.
3. **Some descendant changes are deliberately not bound (a question for the spec owner, not a defect).** If B keeps its ID and `part_of` but its scope declaration changes, or its selector stops resolving so its region goes absent, the tuple doesn't change. All of its bytes still route to the same subject, so the release still applies. I read the draft (lines 15 and 17) as binding only the named declarations, which makes this consistent. The scope owner should confirm that reading.
4. Style: `legacy_release.py:151` is longer than the surrounding lines.

### Not executed
- No tests run, so I have nothing showing the new negative fails without the repair or that the positive passes with it.
- Fixture manifests not read (they're outside the archive).
- Admission and Dispatcher callers not traced beyond `enactment_preflight`.
- Broader build review, replay/checkpoint effects and the L8k consumers are out of scope.
