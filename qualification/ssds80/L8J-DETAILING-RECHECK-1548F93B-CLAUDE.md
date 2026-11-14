# L8j Claude narrow detailing recheck — 1548f93b

**PASS.** Both repairs in `change.diff` are correct against the code in this archive, and both have trajectory tests in the draft. I found nothing material.

The diff changes 3 bullets and 2 evidence bullets in the draft, plus one cosmetic fix: it adds a missing closing backtick after the Manual SHA on line 3. Nothing else changed.

**1. S1 revocation survives loss** (draft line 10, test at line 26)
- **The old rule would have revived the proposal.** `Judgments.upheld` at `judgment.py:97-110` also requires `s.cont(a)` and `not self.contested(a)`. After a loss where only the proposal is listed as held, the adjudication fails `cont`, so the revocation would disappear. The draft describes this risk accurately.
- **The new rule keeps the revocation.** `State.status1` at `state.py:948-953` returns `REVOKED` through `State.upheld`, which only requires `in_force(a)`. `in_force` checks continuity only for records that loosen a restriction (`gate` → `relaxer`, `state.py:867-877, 918-919`). An UPHELD adjudication of an ordinary challenge doesn't loosen anything, so it needs no continuity and survives loss (§5.3).
- **An open challenge still doesn't dispose of the proposal.** Disposal requires `== REVOKED`, and `BLOCKED`/`PROVISIONAL` are separate values, so the existing "unresolved challenge alone does not dispose" rule still holds.
- **Non-material note.** Under `status1`, an upholding that has an open blocking counter-challenge still revokes. That's because `counter(c)` exempts it at `state.py:929`. `Judgments.upheld` would not revoke in that case. This follows the same §5.3 polarity, so it isn't a defect, but it could be worth adding as an optional test case.

**2. Stale-scope REF_BASE on the status record only** (draft line 8, test at line 27)
- **Why it has to stay at record level.** If REF_BASE went into the request-level `reasons`, it would wipe the authenticated base. `listed` becomes `{}` (`engine.py:1271`), `base` becomes `None` (`:1303`), and if `authorized` then fails, `withheld="REF_BASE"` (`:1348`) refuses every never-lost record (`:1353-1357`). The draft avoids all of this by leaving the valid request base in place and refusing only the status record.
- **Salvage still works.** A record-level entry in `refused` makes `blocking()` (`:126-132`) reject the request, but `auth.ok` stays true. The salvage path (`:805-814`) then admits never-lost records, and the status record's refusal isn't overwritten because `read` only covers never-lost IDs. The proposal itself is `PROPOSED`, which isn't adverse, so it isn't never-lost (`request.py:160-173`) and can't be salvaged. That matches "a co-submitted never-lost report survives" with "no status append."
- **Existing behaviour is untouched.** The request-level check (`:1257-1261`) and its `withheld` handling stay as they are.
- **Retries recheck automatically.** Each retry runs `_admit_once` again, which re-derives from the held head (`:766-769`). So the requirement to recheck the held prefix on retry is met by the existing loop (`:752-764`).
- **Placement is right.** The check has to run after `authenticate` (`:1273`) to read the authenticated issue position, which the draft requires. Note that the existing record-level `own` checks (`:1191ff`) run before authentication, so the build can't put the new check there.

**One optional wording fix (not material):** "The valid request base remains valid for co-submitted records" could be misread as saying those records are admitted. The request is still rejected. Only never-lost records are salvaged, and other co-submitted records aren't admitted.
