# L8j Claude narrow detailing recheck — 8dec7053

**Verdict: NO-PASS.** There is one material finding, which is a gap at the stale-signature / scope-break edge. B1–B4 and the other edges you listed check out against the supplied source.

I read `change.diff`, `SD-200.txt`, the draft, `authenticate.py`, `request.py`, `engine.py` (lines 1–863 and 1240–1440), `judgment.py`, `content/view.py` and `a11_model.py`. Nothing was built, run or tested. I also could not hash anything with Read/Glob/Grep, so the SHA-256 `6bfcfb4c…1245` is not verified. The diff's after-text does match the draft file line for line.

## Material finding

**F1. The existence lower bound doesn't name a scope interval, so a stale signature can reach across a scope break before its base.**

- The draft says an exact triple "must have existed at or before that base" (draft:8). For envelope-only Investigator proposals it says the target "already existed by issue". Neither requires that existence to fall inside the uninterrupted effective-scope interval that contains the base or issue position.
- SD-200's refusal only checks for an interruption between the signed base and the pre-entry position.
- Vectors are then resolved "under the uninterrupted effective subject scope ending immediately before the record's entry" (draft:8).
- The case that gets through:
  1. Triple T exists in interval I0.
  2. The subject's scope changes, then returns to the same `scope_id` (start of I1).
  3. A request is signed at base B inside I1, while the subject is at a different revision than T.
  4. T recurs later in I1 through a content restore.
  5. The original request is submitted.
- Result: the existence check passes on the strength of I0, SD-200 sees no break after B, and the record is admitted. It then picks up I1 source vectors that were created after the signed base. The only pre-base evidence the signer could have had for T sits across a scope break.
- This is the same hazard SD-200 refuses, with the break before the base instead of after it. It also conflicts with "A proposal targeting an earlier scope interval can be retained as history": the resolution clause would give that historical proposal current-interval vectors.
- The revision hash doesn't prevent this. `cid()` includes the term arguments (`content/view.py:276-292`) and `scope_identity` hashes only the terms (`view.py:421-424`). So a returned scope gives the same `scope_id`, and restored content gives the same `rev`, meaning T can genuinely recur after a break.
- Needed fix: tie existence to the interval. Either:
  - refuse (REF_TARGET or REF_BASE) unless T existed within the uninterrupted interval that contains the signed base (or the authenticated issue position) and continues to pre-entry; or
  - state that such a record is history-only and gets no source vectors from a later interval.
- Add a test for "T in I0 → break → signed in I1 before T recurs → T recurs → original request".

## Rechecked and holding (unexecuted evidence)

- **Signature coverage of the base.** `request_message` is `request_id({**request, "binding": None})` (`request.py:144-147`), so it covers `base_position` and `base_commit`. The human, HARNESS credential (`authenticate.py:237`) and co-signature (`authenticate.py:350`) all verify that message. A MANUAL or GIT_ENVELOPE envelope signature covers only `envelope_digest` (`request.py:136-137`), and `issued_at_position` is part of the signed envelope (`authenticate.py:215-224, 318`). The draft's split between signed-base and issue-position lower bounds is correct.
- **Existing REF_BASE.** It is request-level only and accepts a stale base (`engine.py:1257-1261, 1426-1436`). Adding a record-level freshness check after authentication (`engine.py:1266-1278`) is new and doesn't disturb that. Retry re-derives at the new held head (`engine.py:752-767`).
- **Disposal and continuity.** `Judgments.upheld` exists and requires in-force, continuous, uncontested UPHELD (`judgment.py:97-110`). Removing the old "continuity floor" wording in favour of §23.6 withholding (low proposals included) matches your direction.
- **No new human compromise policy.** `_human` has no compromise cutoff (`authenticate.py:479-486`); only envelope and runner/dispatcher keys are checked against `roots.compromised`. The draft's stated limitation matches the code.
- **Identical unit ID sets.** `a11_model.status` requires `set(xunits) != set(cur)` → no count (`a11_model.py:261`). The draft's step 2 and its divergent-member-set sentence agree with this.
- **Same-entry structural effects** are excluded from the source prefix, and a same-entry break blocks application. This is internally consistent.
- **Equivalence owner scope.** The draft now says correctly that the generic writer doesn't enforce same-scope edges and that L8j enforces it in its own use. That is consistent with `_on_chain`, which ignores scope (`judgment.py:195-219`).
