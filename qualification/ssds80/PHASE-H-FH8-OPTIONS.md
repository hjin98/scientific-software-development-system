# Changing a ledger's witnesses: the options for finding F-H-8

Decision brief for the stakeholder, 2026-12-23. Governing SSDP version: 7.2.1. Code read and tested: `74133e57d`.
Author: Claude Opus 5.6. Not independently reviewed. It changes no code, plan or Manual text, and does not start H1d.

## In short

A ledger can end up with two versions that both read as current, after its witnesses are changed and an older copy is
then restored. The Manual says this cannot happen (§23.1), but its recovery rules allow it (§23.8). The Phase H plan
therefore lists it as a candidate **SERIOUS CHALLENGE** to the accepted architecture, which is yours to decide.

**Recommendation: option 1.** When the witnesses change, the old ones also keep the signed change itself. An older copy
that asks them then learns that the witnesses changed, and where the new ones are. This keeps the Manual's promise. It
needs a Manual amendment, which you would accept separately, before H1d is designed.

Nothing is urgent. No `ssds` command offers a change of witnesses today. Only a prepared recovery record that someone
edits by hand and signs could make one.

## The problem

*Witnesses* are the separate places that hold a signed fingerprint of each ledger entry. A copy of the ledger is current
only if enough of them confirm its last entry.

1. A ledger has witnesses A. It moves to new witnesses B, by a signed entry, and goes on. From then on only B hears of
   new entries.
2. Someone restores the ledger's home from a backup made before the move. That copy knows only A.
3. A shows it the fingerprint of an entry it does not have. The fingerprint does not say that the entry was a change of
   witnesses. It looks exactly like an ordinary lost entry.
4. The operator signs a loss, which is the correct step for an ordinary lost entry. A confirms it.
5. The restored copy is now current according to A, and the newer copy is current according to B. Neither can see the
   other, and both can go on.

No witness has failed, and the operator followed the rules.

### What the tests show

Run on throwaway ledgers, on the integrated code, in all three deployment classes:

| Case | Result |
|---|---|
| All witnesses replaced, everything answering | Both copies read as current. This includes `LOCAL_TRUST`, the one-witness class that `ssds` creates today; the finding had shown it only for `TEAM` |
| One old witness kept (`TEAM`, `HARDENED`) | The restored copy still reads as current. The newer one notices only while the kept witness answers |
| What A shows after a change, against after an ordinary entry | The same form: only the fingerprints differ |
| Old witnesses silent when the older copy is restored | It reads as not current, which is safe. A human can still move it to a third set, and then both read as current |
| Old witnesses all silent at the change, and back later | The restored copy reads as current with no human act at all |

The last two rows are outside the Manual's promise. It treats a set as lost when more witnesses are gone than the class
tolerates, and says that going on then rests on an assumption (§23.8). No option below removes them; option 1 narrows the
last one.

## The options

### Option 1 (recommended): the old witnesses keep the change itself

When a change is made, the old witnesses receive the signed change entry along with its fingerprint. It names the new
witnesses and carries the human approval, so neither a witness nor the ledger's host key alone can invent one.

Recovery then follows it. An older copy that finds such a change asks the new witnesses, and from there any later set. A
loss or resolution is judged by the set that is in force now, and must be recorded there and at every set passed on the
way. The newer copy then sees it and stops reading as current. If the set in force does not answer, recovery waits.

- **Keeps the promise?** Yes, wherever enough old witnesses stored the change when it was made. Any group of them large
  enough to read from then includes an honest one that holds it.
- **Cost to you:** recovering an older copy also needs the newer witnesses to answer. If they are lost for good, a human
  must say so, as today. The old witnesses' hosts learn where the new ones are.
- **Cost to build:** a new item for witnesses to store, and more work in the recovery gate. How ordinary reading works
  does not have to change for this finding.
- **Manual:** an amendment to §23.3 (what witnesses hold), §23.4 (why it is sound), §23.6 and §23.8 (where a loss is
  recorded). §23.1's promise stays as it is.

### Option 2: always keep some old witnesses

Overlap cannot give the guarantee with the three classes as defined. In `TEAM`, with only one of three replaced, a loss
can be held by the replaced witness and one kept witness, while the newer copy reads the other kept witness and the new
one. Each side has enough answers and they never meet. `LOCAL_TRUST` has only one witness, so it can keep none.

### Option 3: every copy goes on asking all earlier witnesses

The newer copy would see the conflicting loss at A. This gives the guarantee only while enough of every earlier set goes
on answering, forever. Replacing a failed disk would then close the ledger. It also favours the wrong side: the newer
copy stops, and the restored older one carries on.

### Option 4: never change witnesses; retire the ledger and start a successor

Retiring already works: one signed statement at an old witness stops every older copy that reads it. But a successor
means a new ledger and re-encoded records for each change of a disk or host, and that migration is not built (H5). It
also fails in the most likely case: when the only witness is lost, nothing is left to hold the retirement.

### Option 5: ask the human, or narrow the promise

Either the operator must state that no change of witnesses was lost before signing a loss, or the Manual says that the
promise does not hold across a change. Today's command already warns the signer. This is the cheapest option, with no
new mechanism. But two current copies remain possible, and the operator is asked something the ledger cannot show them.

### Option 6: decide later

This is safe for now, because no command offers a change of witnesses. But H1d stays blocked, and so does the only way forward for
a ledger whose witnesses are lost.

| Option | Two current copies ruled out? | Works when a witness is replaced because it failed? | Manual |
|---|---|---|---|
| **1. Old witnesses keep the change** | **yes, within the fault model** | **yes, on the assumption the Manual already states** | **amended; promise kept** |
| 2. Keep some old witnesses | no | not in `LOCAL_TRUST` | no gain |
| 3. Ask all earlier witnesses forever | only while they all go on answering | no | amended |
| 4. Retire and start again | yes, if the retirement can be written | no | witness changes removed |
| 5. Ask the human, or narrow the promise | no | yes | promise narrowed |
| 6. Decide later | not reachable today | no | unchanged |

## A second choice, if you take option 1

**Should every change use entirely new witnesses?** I recommend yes. A witness is a location, so the same host can serve
again under a new, empty location.

Witnesses that count for both sets caused one of the known faults here (F-H-5) and much of the trouble in the earlier
design rounds. Ruling them out makes H1d smaller. The cost is that replacing one failed witness out of three means
setting up three new locations. The check below covers only this form.

## How far option 1 has been checked

I wrote a small model of the rules, separate from the product code. It makes random sequences of entries, changes,
restored copies, losses and crashes, with as many silent and faulty witnesses as each class tolerates. A faulty witness
here is one that denies what it holds. After every step the model looks for two versions that can both read as current.

| Class | Today's rule: runs with two current versions | Option 1: runs with two current versions |
|---|---|---|
| `LOCAL_TRUST` | 301 of 3,000 | 0 of 40,135 |
| `TEAM` | 324 of 3,000 | 0 of 26,486 |
| `HARDENED` | 35 of 1,584 | 0 of 12,057 |

About 14,700 of the option 1 runs included a loss. The model also changed the design. The first form recorded a loss only
at the first and last sets and failed 3 of 3,000 `TEAM` runs, which is why it must be recorded at every set on the way.
Option 1 also needs the repair already known for finding F-H-4, about what an older set may count.

This is evidence, not proof. The model covers entirely new witnesses, changes made while enough old ones answer, and one
running home at a time, as the plan already assumes. It does not cover the product code, retirements, or witnesses
declared lost.

## What stays open under option 1

- **A change made while the old witnesses are unavailable.** They cannot be given the change. If they come back later, an
  older copy that asks them can read as current. H1d can narrow this by writing the change to them as soon as the current
  home sees them again. The practical rule is never to put a replaced witness back into use.
- **The other known faults of witness changes** (F-H-4, F-H-5, F-H-6) are still H1d's to repair.
- **The advice for real ledgers stands** until H1d is built: do not change witnesses, and approve no loss on a copy that
  may be older than such a change.

## What happens after your answer

With option 1, the next step is the text of the Manual amendment, checked by both model families and then brought to you
to accept. Only after that would I ask to detail H1d. Building, merging and pushing are each asked separately.

## Sources

Manual §22.4, §23.1 to §23.8 and §24.2 (`orchestrator/docs/ssds-8.0-architecture.md`); Phase H plan §3.1 (C-RET), §3.3 and
§10 S-11 to S-15; Phase F plan F59 to F62; `ledger/qualification.py`, `admission/loss.py`, `admission/engine.py`, `cli.py`.
The probes, the model and their output are kept outside the repository, in the scratch folder `phase-h/fh8-options/`. No
real ledger was read.
