# L8j Claude narrow detailing recheck — 3b00d147

I found **one substantive blocker** in the draft's repair, and it probably needs a **genuine decision**. The rest of the repair holds up.

I couldn't check the archive's SHA-256 because I had no shell. The diff's header (`4d102eee..d68256b8`) and its post-image text match `workplans/active/SSDS-8.0-G2-L8J-DETAILING-DRAFT.md` exactly.

## What the repair gets right

- **All-vectors rule.** Resolving every matching vector even when the target is current is correct. A stale base is admissible as built (`orchestrator/src/ssds/admission/engine.py:1426-1436`). Byte-preserving refinement keeps the same triple (architecture R6, line 286). Nothing in the record pins which member vector the signer saw.
- **Exact-triple fast path.** It is still sound. The triple `(s, scope_id, rev)` with the same `rev` means the same subject bytes, so different partitions of those bytes don't matter. The fast path is correctly limited to the record's own uninterrupted interval (draft step 2).
- **Same-target supersession.** Using the same rule for every bounded vector, so supersession can't pick a convenient source vector, is consistent with "supersession on the same target never reaches content the superseder did not judge" (architecture line 406).
- **Scope reversion.** "A re-recording after a scope break cannot restore a proposal from the old interval" fits with tenure restart (line 296). The new test separating a same-scope return from a break followed by a return covers it.

## Blocker: a stale request admitted after a scope break and return

The draft picks the record's scope interval as "the uninterrupted effective subject scope at the record's Admission position". The same exact triple can occur again after a scope break: architecture line 476 says "a challenge on a triple binds every tenure in which the triple recurs". `scope_id` depends only on the declared terms, and a return to the same bytes gives the same `rev`.

So the failing case is:
1. A human signs a proposal with `base_position` in interval I1, on triple T.
2. The scope changes, then returns with the same bytes, which starts interval I2 with T current again.
3. The request is admitted in I2. The existing check accepts it, because it looks for T at any position up to the head (`engine.py:1126`, `:1221`).

Under the draft, the record is assigned to I2 and applies there directly through the exact-triple fast path. That is a proposal signed against the old interval taking effect in the new one, which the scope-reversion sentence says cannot happen. The tests only cover a stale request signed before a byte-preserving refinement, not before a scope break.

The closest precedent goes the other way. A `NATIVE` D1/D2 acceptance names its revision run, which is "known before the event", and is current only in that run (architecture line 721). Status proposals carry no such binding.

**Why a decision is needed:** I see three options.
- **(a)** Keep the admission-position interval, as the draft implicitly does now.
- **(b)** Use the request's `base_position` as well. If a scope break lies between the base and admission, the record stays history only.
- **(c)** Refuse such requests at Admission.

None of these is automatically the safe choice, because status is the minimum over the proposals that apply. Dropping a low proposal can *raise* the result. Manual §19.3 ("until it is recorded again") might settle it, but the Manual isn't in this archive, so I couldn't check. Unless §19.3 settles it, this is the kind of open alternative the draft itself says to send to Stage S. I'd lean towards (b), if `base_position` is covered by the human's authentication. The field exists (`orchestrator/src/ssds/admission/request.py:8`), but I didn't confirm it is signed. Whatever is chosen, add a stale-base request across a break and return to the real-owner tests.

## Smaller wording fixes (not blockers)

1. **Target existence.** The draft requires the target triple to have "existed through the request base". Admission's `REF_TARGET` check accepts any triple seen up to the head (`engine.py:1126`), so a triple that first appeared after the base would pass. Say whether L8j adds a check at the base or relies on the existing one.
2. **Upper bound.** Say whether "bounded above by that record's admitted prefix" includes the record's own entry. A structural refinement can be admitted in the same entry as the proposal.
3. **Cost of a refinement.** Inside an interval, a byte-preserving refinement adds a vector with a different unit-ID set. Unit-set inequality blocks carrying (`qualification/ssds80/models/a11_model.py:261`), so every record on that triple, including ones signed after the refinement, can never move to a later revision. It has to be re-recorded on the new exact triple. That's sound, but the draft should say so and include it in the byte-preserving refinement test.
