# L8j Claude SD-200 interim recheck — caf6586c

**Verdict: the 3b00d147 blocker is closed. I found one narrow new material finding, which needs a one-sentence pin before build. Nothing else blocks.**

**Not verified:** With only Read, Glob and Grep I could not compute SHA-256, so I have not confirmed that the draft matches `0f57c259…15b1`. I read `workplans/active/SSDS-8.0-G2-L8J-DETAILING-DRAFT.md` as archived, and it matches the post-image in `change.diff`. I did not read the evidence logs under `/tmp/ssds-l8j-20261114`, because they are outside the archive. That means the new baseline-fixture claims at draft line 30 are checked against the code only, not against the logs.

**Blocker closure (break-and-return)**
- SD-200 picks "refuse and require fresh signature". Draft line 8 turns that into a REF_BASE refusal when the subject's scope was interrupted anywhere from the signed base to the held pre-entry position, "even if the exact triple returned".
- Draft line 27 requires the original request to be refused with REF_BASE and no status append, and a fresh signed request to count. That directly covers the stale-signed case that was missing before.

**Signed base:** confirmed. `request_message` (`request.py:144-147`) signs `request_id` with the binding set to None. `request_id` hashes every field except `request_id`, so `base_position` and `base_commit` are inside the signed message. Human, co-signed, harness-credential, runner and dispatcher bindings all verify that message (`authenticate.py:237,350,449,471,482`).

**Earlier target existence:** confirmed as a real gap the draft now fills. The existing check `named_triples - triples()` (`engine.py:1122-1128,1221`) takes the union over positions `0..s.n`, the held head. So a triple that first appeared after the request was signed would pass today. The new rule ("existed at or before that base", refused with REF_TARGET) is needed and correctly bounded. One build note: this check runs per record (around line 1221), before the request-level base check (line 1258). It must guard against a base position that is out of range or not an integer.

**Held head and retry:** confirmed. Every retry kind calls `_admit_once` again (`engine.py:752-763`), and each call re-reads `held_head()`, re-derives and re-validates. A check placed in `validate` therefore repeats on every retry. Two wording points:
- Admission uses a single-ref compare-and-swap (`commit`, line 720), not a lock. "Held head lock" should read as the held head of that attempt.
- REF_BASE is a recorded REJECT: an entry is still appended. Resubmitting the identical request returns that recorded decision (`engine.py:773-775`). "Pre-append refusal" should not be read as "no entry"; the evidence line's "no status append" is the right test.

**Evidence obligations:** these are enough for the blocker: break-then-return refused with REF_BASE, a fresh request at the new base counting, a target first existing after signing refused independently, and same-scope return kept distinct from break-then-return.

**New material finding (salvage):** On the existing REF_BASE path, a request-level REF_BASE sets `base = None` (`engine.py:1303`) and can withhold every never-lost record with REF_BASE (`engine.py:1348,1353-1355`). That suits an invalid base. Here, though, the base is valid. If the builder adds the scope-break code to the request-level reasons the same way, a challenge or report submitted in the same signed request would lose salvage. That would contradict Manual §8.3 step 6. The draft should state that the base stays valid for this refusal and that co-submitted never-lost records keep their own salvage. It should also add one evidence case for this.

**Non-blocking notes**
- On MANUAL and GIT_ENVELOPE task routes without a co-signer, nothing signs the request itself; the envelope signature covers only the envelope. "Require a fresh signature" therefore only means something for signed bindings. Counting needs a human, who always signs, so this is harmless, but the sentence could say so.
- "The uninterrupted effective subject scope ending immediately before the record's entry" reads awkwardly for a target in an earlier scope interval. It would be clearer as "the target triple's own uninterrupted interval, bounded above by the pre-entry prefix".
- Draft line 3 still has an unclosed backtick before `38f75696…`.
