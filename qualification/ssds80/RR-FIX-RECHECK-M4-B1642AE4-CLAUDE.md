> **Filed check record.** Verdict: **PASS**; note N1 (a prediction worded as "the coverage-basis reading", applied at `fb4f12fb77`). Candidate: `96d31d7583..b1642ae4db` (B1 repair, item 164, detailing 3l). Copied verbatim from scratch below this line.

# RR-fix recheck of m4 (text): B1 repair, item 164 (SD-318), detailing 3l (Claude, D4 same-family checker)

**Verdict: PASS.** B1 is closed. Item 164 is factually accurate, and SD-318 is applied faithfully. One non-blocking note (N1) concerns a prediction in SD-318 and the detailing that uses an undefined term and is incomplete.

- Governing SSDP **7.2.1**.
- **Delta:** `claude/rr-build` `96d31d7583..b1642ae4db` (`b753438aa`, `f08844c89`, `c13a9d83d`, `b1642ae4d`). It was fetched from the refreshed bundle into my clone `/tmp/claude-1000/rr-fix-check-m4` as `refs/remotes/b/rr-build`. The working tree was not checked out over, and `/tmp/claude-1000/rr-build` was not touched.
- **Changed files:** only the stakeholder record and the detailing. There is no code or test change, so no tests were run.
- `git diff --check` is clean.
- **Constraints kept:** nothing committed, no network, `~/.ssds` untouched.

## 1. B1: closed

My check's B1 is repaired in the 3k repair bullet (l.97-104), and SD-318 then carries it through 3l.

- **Leading items (l.20-40), §2.1 (l.355-385), item 17 (l.1288-1350) and §10's "Closes when accepted" (l.1154-1158):**
  - containment coverage is stated as decided, citing SD-165 C19 (a), I2 l.675-678 (quoted) and SD-268 (a);
  - SD-314 is said not to displace that rule.
- **SC-RR-CONTAIN is re-owned to Manual §10 / §13.7**, quoting both, with SD-165 and SD-268 (a) co-affected. The four interacting rules are stated, including catalogue §1.5's `cid`.
- **The per-piece branch is gone.**
  - m4 is "closed by route (a)" in the leading items, §7.5's m4 row and item 17.
  - Route (b) is kept only as a moot source note (item 17, l.1348-1370). Its "per-piece" wording there is the hypothesis being stated, not a live branch.
- **"Catalogue §4.3, through SD-314's owner" and the three-option question** appear only in the 3k history note, which the repair bullet labels as history.
- **The pre-existing-wait claim is accurate.** At `1f5436be`, `workflow.py` l.1535-1536 (`_item_level_revalidations`) skips on `any(self.s.cur(u) != rev ...)`. `5f0347f89` ("REREVIEW slice 1", between `1f5436be` and the tip) moved this into `_item_level_route`.
- The repair's summary of my check is accurate: no-op 4 OK, mutant 4 failed.

## 2. Item 164 and SD-318

**Factual accuracy against source and my report: accurate.**
- Commit `6ed1283a` and the `ContainedMove4` cells at both schemas.
- Containment as accepted text, with the right locators.
- The manifest-only rescope.
- `cid` hashes term arguments.
- The part review stays current and both parts stay `DISCHARGED`.
- Form 1 derives no `REREVIEW`; row 2 (a) leaves a lost `PASS` with no `REVALIDATE`.
- The item stays `OPEN` with no route.
- The wait is pre-existing at `1f5436be` (l.1535-1536) and was extended by `5f0347f890`.
- "SD-314's second consequence" correctly names SD-314's covered-move bullet.

**Convention: consistent with item 163.**
- A bold numbered heading with the date.
- A context paragraph.
- "The author asked in the session:" with a block quote.
- "The options shown were …"
- "The stakeholder answered:" with a block quote.
- Decision bullets.
- A "Not yet accepted" line, which now correctly drops "waits on m4".
- The quoted question is consistent with the facts: containment is "allowed (SD-165, I2)", row 2 (a) is pre-existing, and the owner is Manual §10/§13.7.

**Scope against the answer.** The answer was "Claim limit + amendment later". SD-318's three main points follow from that choice and the question asked:
- the build is not held;
- the strand is a claim limit of this build and of the integrated row 2 (a) route, as the question itself described;
- the challenge stays open for the owner, and the amendment is follow-up work, undecided.

The exception is one added sentence; see N1.

## 3. Detailing 3l

**SD-318 is applied accurately and without loss** in the leading items, §2.1, §7.2 (the RR-7 row), §7.5 (the m4 row), §10's closure list, item 17 and the owner item (item 17, l.1340).

- **"No SERIOUS CHALLENGE blocks this build's acceptance" is now true** under SD-318.
- **The open status is kept wherever needed.** SC-RR-CONTAIN stays open for the Manual §10/§13.7 owner in each of those places, not just stated as resolved.
- **Acceptance waits** now on "one Codex Sol check of the production delta … and then acceptance". This matches item 164's "Not yet accepted" line.
- **No stale wording remains outside history notes.** A grep for "per-piece", "three-option", "either branch", "First owner", "one open" and "catalogue §4.3, through" finds them only in:
  - the 3k/3l history notes (l.66, l.98-101);
  - route (b)'s moot source note (l.1362, l.1369).
- **The non-goals** ("no … stakeholder-record text") still hold for the draft. The record change is the coordinator's separate commit.

## Note (non-blocking)

**N1. "Would flip under the coverage-basis reading."**
- **Where it appears:** SD-318 in item 164, and the detailing at l.40, l.850, l.1000, l.1338 and l.1347.
- **"Coverage-basis reading" is defined nowhere.** It echoes only the option label "Amend now: coverage basis", whose content is not recorded.
- **The prediction is incomplete.** Under the other option offered ("member move reopens"), the cells would also flip: part `o1` would reopen, so the pinned "both parts `DISCHARGED`" assertion fails.
- **It is not a stakeholder choice.** It is an author prediction placed in a decision bullet.
- **Owner:** the record author / coordinator. Suggested wording: "they would flip under any amendment that ends the wait". Alternatively, state each option's reading in one clause. Either fix is cheap.

## The three required answers

1. **Material findings:**
   - B1 is closed.
   - Item 164 is accurate and follows the record's convention. SD-318 stays within the stakeholder's choice apart from N1's added prediction.
   - 3l applies SD-318 without loss, and "no SERIOUS CHALLENGE blocks acceptance" is true, with SC-RR-CONTAIN kept open for its owner.
   - One non-blocking note (N1).
   - No agents were launched.
2. **Realized results:** reviewed text only; no tests were run.
   - **Examined:**
     - the full diff of both files;
     - `git diff --check`;
     - the integrated base's `workflow.py` l.1515-1545 at `1f5436be`;
     - the ancestry of `5f0347f89`;
     - the record's conventions at items 160-164;
     - a stale-wording grep of the 3l detailing.
   - **Not examined:**
     - the session itself (the quoted question and answer cannot be checked against it);
     - parts of the detailing outside the diff, beyond the grep;
     - the record's unmaintained "Not covered" summary list.
3. **Variants:** none. One text review, from clone `/tmp/claude-1000/rr-fix-check-m4` at `b1642ae4d`.
