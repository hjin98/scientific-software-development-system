# L8j Claude final scope-interval recheck — b362b567

**PASS.** The change closes my F1 from claude-8dec7053, and I found no new blocker caused by it.

I couldn't check the SHA-256 because I had no shell. I matched the diff text against the draft with Grep, and the new sentences are there (`workplans/active/SSDS-8.0-G2-L8J-DETAILING-DRAFT.md:8`, `:27`).

**F1 scenario: T exists in an old interval, then a break, then a request signed at a base in the new interval where T doesn't exist yet, then T recurs later.**
- **Signed base:** the target check now requires that the exact triple existed "within the uninterrupted effective subject scope that contains the authenticated base, at or before that base". Anything else is refused with REF_TARGET, "even if an identical triple existed in an older interval". So the old copy of T can't serve as the target. T recurring after signing doesn't help either, because existence is judged at or before the base.
- **Envelope-only Investigator request:** the target "must have existed within that same interval by issue", and scope must be uninterrupted from the issue position. These are independent lower bounds on the request-base check. If the issue position is in the old interval, the break gives REF_BASE. If it is in the new interval, T is unknown at issue, so REF_TARGET.
- **Tests:** the evidence section now covers this exact case. It tests an identical triple before the break, a request signed at a different revision after the break, and the triple recurring only after signing. It also states that the earlier interval supplies no target.

**Other checks:**
- **Break after signing:** this still fails. The SD-200 pre-append REF_BASE is unchanged: if scope was interrupted between the signed base and the held pre-entry position, the record is refused "even if the exact triple returned". The draft also still requires a fresh signature after the break and still tests the original signed request getting REF_BASE with no status append.
- **Old records:** the draft now says "Existing admitted records in earlier scope intervals remain available as history." The old wording ("A proposal targeting an earlier scope interval can be retained as history") could be read as letting a new proposal target an earlier interval. That reading is now gone. History is kept, and the rule that later positions cannot add source vectors to an old record is unchanged.

**Notes, not blockers:**
- Your brief mentions "above founding position", but that phrase isn't in the draft. The lower bound is the start of the interval that contains the base, which gives the same result.
- The draft doesn't say which interval a base belongs to when it sits exactly on a scope-breaking entry. The existing rule that an entry's own structural effect falls outside the prefix suggests the answer. It's worth a test, but it isn't needed to close F1.
