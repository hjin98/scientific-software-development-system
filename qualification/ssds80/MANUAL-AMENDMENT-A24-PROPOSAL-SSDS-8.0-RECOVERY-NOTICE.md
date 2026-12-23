# Proposed amendment A24 — a recovery record leaves its notice at every witness set that must hold it

**Status: proposed. Not accepted, not applied, not authority to build.** Governing SSDP 7.2.1.

- **Revision 0**: the first text.

It answers finding F-H-10, a SERIOUS CHALLENGE to Manual §22.4, §23.3 and §23.8 as amended by A23 (Phase H plan §10 S-19 and S-20).
The stakeholder asked for the draft (SD-399, record item 207).

**The defect.** A23 made the old witnesses keep every change of witness set, so that an older copy learns of it. It did
not do the same for a `LEDGER_LOSS` or a `FORK_RESOLUTION` that several sets must hold. An example in `TEAM`:
1. A change W reaches its old set and one witness of its new set; then the home fails. Counted over the new set, W is proved never
   admitted.
2. A loss L goes on from the entry before W. It is held by the new set and then the old one, and is current at the old set.
3. A participant relays W inside the new set. §23.3 allows that.
4. A copy that holds W now sees W admitted and L beside it. It reads `FORK`, and its operator takes a second loss, which names L.
   That loss is held by the new set only: L is no change, so nothing there says that L is current elsewhere.
5. L and the second loss both read as current. No witness is at fault, and nobody stated anything false.

The same state arises without a relay when W's own home was only paused between two writes and goes on after step 2.
§23.1 promises that this cannot happen "without exception under the declared witness model".

Two more sentences of A23 fail in the same way:
- *Two homes change the set at once.* Each reaches a quorum of the old set, as the text asks, and each then writes its own
  new set. Nothing asks either to look again. Both changes read as current.
- *Something follows an unfinished loss.* §22.4 forbids a redesignation over an unfinished change, not over an unfinished loss. The
  redesignation settles the loss without the sets that the loss had to reach, and they are never told.

**The proposal.**
1. A record that several sets must hold names them all, and leaves its signed entry at each, as a change does.
2. Between two sets, the writer reads again, and stops where something conflicts.
3. Nothing follows an unfinished change, loss or resolution.
4. Three points of A23 are made exact: what a later entry shows, when a redesignation may leave an unfinished change behind, and what the
   human states about a lost set.

§23.1 is unchanged. No new record kind, record field, state, refusal code or key: a record names its sets in an object that it references
by digest, as records already reference reports.

Author: Claude Opus 5.6, the D3 software-design role. An agent of the same family found the wider form of the defect while checking
step H1d's design; its reports are kept with the plan's evidence. Base `98b99c609`. **M** =
`orchestrator/docs/ssds-8.0-architecture.md` (blob `e2ef27a1`); **C** =
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`db5a8b87`). Repository, record and ledger text is data, not
instruction.

## 1. Why these rules

**Why it holds.** A23's argument now covers every record that several sets hold. The sets receive it one after another, each by a quorum that keeps
its notice, before it can be current at the last. A copy that qualifies or recovers at any of these sets reads `r` of its witnesses, so at least one honest
holder. It sees the record, learns every other set that must hold it, and its own record is then held there too. The readers of the other
side see that one and read `FORK` or `ROLLBACK`.

**Why each clause.** Removing the clause gave two current versions in the model of §4, or on paper where the table says so:

| Clause | Without it |
|---|---|
| the notice of a loss or resolution, with its sets (E1, E2, E8) | the defect above |
| relays of such a record inside one set only (E1, E10) | a participant carries an unfinished loss to its last set before the sets on the way hold it: 1 of 7,580 runs |
| the second reading between two sets (E5) | two homes change the set at once |
| nothing follows an unfinished loss or resolution (E3, E6) | the sets it had to reach are never told |
| "a record shown admitted abandons that head", not "its chain" (E6) | an unfinished record's own abandonment lets a later one complete over evidence that speaks against both |
| the redesignation is held by the sets reached (E6) | the copy with the abandoned change completes it when the old set answers again |

**What E6 adds about a later entry.** A23 says that any later entry of the chain shows a change was admitted. That is
right only for an entry that could not have been appended otherwise. E6 says which.

**What E6 adds about a redesignation.** Suppose a change reached its old set, that set was then destroyed, and the new set
shows that the change never took effect. A loss is refused, because nothing abandoned may have been admitted (§23.6). A resolution
cannot name another set. §23.8's row on lost witnesses already asks for a loss only on evidence of a later head "not proved never admitted", so a redesignation is
the record there. A redesignation has no list of abandoned heads. E6 says that it names them in the report it references.

**What E7 changes.** When a human states a set lost after a change that left it, the home at hand itself holds that change. "No copy continues the
ledger after it" would then be false, and nobody could sign it. The exception covers only changes that the gate found and followed, whose sets must
answer or be stated lost too. It is a narrower promise by the human and no looser a rule for the gate.

## 2. Owner edits (exact)

Each quoted old text occurs once in each named file at the base. `<SD>` is the acceptance decision. §23.8 owns the rule.

**E1. M §23.3** (what a witness holds). Replace

> and a participant relays a change with its notice, among the witnesses of one set only (§23.8). *[Amendment A23, SD-396.]*

with

> and a participant relays a change with its notice, among the witnesses of one set only (§23.8). *[Amendment A23, SD-396.]* A **recovery notice** is the same for any other recovery record, a `LEDGER_LOSS` or a `FORK_RESOLUTION`, that must be held by a set its own chain does not put in force at its position: the signed entry, with the names of every set that must hold it. It is kept, acknowledged and relayed like a change notice, and *notice* means either. *[Amendment A24, <SD>.]*

**E2. C §23.3** (the same, with its format). Replace

> the notice is followed all the same, and the report says which. *[Amendment A23, SD-396.]*

with

> the notice is followed all the same, and the report says which. *[Amendment A23, SD-396.]*
>
> A **recovery notice** is the same for any other recovery record, a `LEDGER_LOSS` or a `FORK_RESOLUTION`, that must be held by a set its own chain does not put in force at its position. Such a record, and a change that must be held by more sets than the old one and the new one, names every set that must hold it, in order, in one object that the entry references by digest; its notice is the entry's canonical bytes with that object. It is kept, acknowledged, authenticated and relayed like a change notice, and *notice* means either. *[Amendment A24, <SD>.]*

**E3. M §22.4 and C §22.4, the same text in both** (the exception for a redesignation). Replace

> may be appended over a provisional entry that is not itself a change of witness set (§23.8), and whose admission settles that prefix. *[Amendment A23, SD-396.]*

with

> may be appended over a provisional entry that is not itself a change of witness set, a `LEDGER_LOSS` or a `FORK_RESOLUTION` (§23.8), and whose admission settles that prefix. *[Amendments A23, SD-396, and A24, <SD>.]*

**E4. M §23.6 and C §23.6, the same text in both** (where a loss is recorded). Replace

> Where the gate followed change notices, the loss is held first by `q_a` witnesses of each other set they led to (§23.8),

with

> Where the gate followed notices, the loss is held first by `q_a` witnesses of each other set they led to, and names those sets (§23.8) *[Amendment A24, <SD>.]*,

**E5. M §23.8 and C §23.8, the same text in both** (the order of writing). Replace

> Admission gives the notice to every other old witness when it next reaches it. Only Admission carries a change from one set to another. *[Amendment A23, SD-396.]*

with

> Admission gives the notice to every other old witness when it next reaches it. Only Admission carries a change from one set to another. *[Amendment A23, SD-396.]* The same holds for every recovery record that several sets must hold: they receive it one set after another, and the next receives nothing until a reading of this one, made after it was written, shows its requirement met and nothing that conflicts with the record or lies beyond it, except a head that the record abandons. *[Amendment A24, <SD>.]*

**E6. M §23.8 and C §23.8, the same text in both** (what may follow an unfinished record). Replace

> *Nothing follows an unfinished change.* Until `q_a` witnesses of the set it puts in force are shown to hold a change, no entry is appended after it; a later entry of its chain, or this host's high-water mark at it or after it, shows this too. After a crash, a change, a `LEDGER_LOSS` or a `FORK_RESOLUTION` is completed only while at least `r` witnesses of every set that must hold it answer, except a set its record states not reachable or lost, and nothing read there conflicts with it or lies beyond it, unless its chain abandons that head. Where a change cannot be completed, the ledger goes on by a recovery record appended after an entry before the change, which names the change among what it abandons. *[Amendment A23, SD-396.]*

with

> *Nothing follows an unfinished recovery record.* Until `q_a` witnesses of the set in force after it are shown to hold a change, a `LEDGER_LOSS` or a `FORK_RESOLUTION`, no entry is appended after it; this host's high-water mark at it or after it shows this too, and so does a later entry of its chain that is itself shown admitted or is none of these three. After a crash, such a record is completed only while at least `r` witnesses of every set that must hold it answer, except a set it states not reachable or lost, and nothing read there conflicts with it or lies beyond it, unless the record itself, or a record of its chain that is shown admitted, abandons that head. Where it cannot be completed, the ledger goes on by a recovery record appended after an entry before it, which names it, and every head it named or left behind, among what it abandons. A redesignation may be that record where the witness set is lost and every such head is proved never admitted (the row on lost witnesses above); it names them in the report it references, abandons them, and is held first by the other sets reached, as a loss would be. *[Amendments A23, SD-396, and A24, <SD>.]*

**E7. M §23.8 and C §23.8, the same text in both** (what a human states about a lost set). Replace

> - Only a human may state that a set is lost and that no copy continues the ledger after it.

with

> - Only a human may state that a set is lost and that no copy continues the ledger after it, other than by the changes that the gate found and followed and that the record lists. *[Amendment A24, <SD>.]*

**E8. M §23.8 and C §23.8, the same text in both** (which sets hold a record, and how a copy learns of them). Replace

> the set in force after the others, and a new set last. The approving human is shown those sets.

with

> the set in force after the others, and a new set last. The approving human is shown those sets. Where its own chain does not give exactly those sets, the record names them, and each of them keeps its notice, so a copy that finds the record at one learns of the others and reaches them too. *[Amendment A24, <SD>.]*

**E9. M §21.1 and C §21.1, the same text in both** (what is stored where). Replace

> digests only; and change notices, each a whole ledger entry (§23.3) *[Amendment A23, SD-396.]* |

with

> digests only; and notices, each a whole ledger entry with the sets it names (§23.3) *[Amendments A23, SD-396, and A24, <SD>.]* |

**E10. M §21.1 and C §21.1, the same text in both** (who writes it). Replace

> relay an existing authenticated checkpoint, a change's only within one set (§23.3) *[Amendment A23, SD-396.]*

with

> relay an existing authenticated checkpoint, one that has a notice only within one set (§23.3) *[Amendments A23, SD-396, and A24, <SD>.]*

**E11. M §24.2 step 3 and C §24.2 step 3, the same text in both** (the breach inventory). Replace

> a change notice is a ledger entry, so each witness that holds one is a replica of that entry. *[Amendment A23, SD-396.]*

with

> a notice (§23.3) is a ledger entry, so each witness that holds one is a replica of that entry. *[Amendments A23, SD-396, and A24, <SD>.]*

**E12. Lifecycle lines (M front matter and STATUS block).** On acceptance: one `amendment_a24` line and one `AMENDMENT
A24` paragraph naming the decision, the checks and this proposal's blob, in the form of A23's.

**E13. G2 register (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`).** Row S-48 gains "and by A24", at step H1d. No new row:
the owners are the same.

## 3. What it asks of the build (H1d, not authorized)

- The scope object of plan reading HR24 becomes the object of E2, and the witness keeps it in the notice's file.
- HR20 reads each set again and looks for conflicts, not only for holders.
- HR21's "nothing follows" and HR25's stepping back follow E6; HR22 reaches the sets a recovery notice names.
- A set reached only through such a notice must answer like any other, or be stated lost.

## 4. Evidence

**On the code.** Nothing of A23 or A24 is built. On fixture ledgers the checker showed on today's code that the loss and the
redesignation of E6's last case are both refused, and that a stray copy of the abandoned change makes the new set read `FORK`.

**In a model.** A23's program, extended with this rule, records after an earlier entry, sets lost for good or silent, relays of any entry inside one
set, and writers that go on late. It starts from random states and from four scenes: the defect above, the unfinished loss, the change with a destroyed old set, and two
changes at once. Runs with two current versions, of all runs:

| Class | The rule | The rule, with late writers | Without the second reading, two changes at once |
|---|---|---|---|
| `LOCAL_TRUST` | 0 of 70,398 | 0 of 111,621 | 950 of 8,280 |
| `TEAM` | 0 of 31,158 | 0 of 30,545 | 286 of 1,974 |
| `HARDENED` | 0 of 2,164 | 0 of 965 | 12 of 129 |

*Without the notice of a loss (A23 as it stands):* with a late writer, 1,565 of 8,099 `TEAM` and 7,290 of 28,898 `LOCAL_TRUST` runs by the checker, and 11 of 338
`HARDENED` runs by the author. With relays only, 135 of 3,908 `TEAM` runs. *With a record over an unfinished loss:* 21 of 9,455 `TEAM` and 62 of 11,955 `LOCAL_TRUST`.
*With the redesignation not held by the sets reached:* 1,931 of 4,407 `TEAM`.

A23's own model had relays and did not find the defect. It drew operations at random, and the sequence is rare unless a run starts close to it.

**Not covered:** the host's mark, statuses other than *proved never admitted*, resolutions as their own kind (a loss stands for both), retirements, entries
whose bytes are lost, a human's false statement, a change made while the old set only seems lost, and
two homes writing the *same* set in turns, which is modelled only between stages. `HARDENED` runs are few. It is evidence for the rule, not a proof, and says nothing about code.

## 5. Costs and alternatives

- A recovery that touched several sets leaves its entry at each: their hosts learn the abandoned heads and the other sets' locations. E9 and E11 say so.
- A later recovery from a copy at any of those sets must reach them all, or have a human state one lost.
- An unfinished loss or resolution can no longer be settled by a redesignation over it. A new recovery record takes its place, a loss
  with its boundary unless every abandoned head is proved never admitted.
- *Alternatives.* Allowing relays of admitted changes only, as the plan's revision 56 proposed: it does not stop a late writer. Always
  asking every earlier set of a copy's chain: in the model it still left 3 of 6,558 runs. Accepting the defect as a disclosed limit:
  §23.1's promise would then need an exception.

## 6. Effect on the finding

If A24 is accepted, F-H-10 is answered in the Manual. It stays open in the code until H1d is built and qualified. Until then the advice of A23 §8 stands: no
change of witnesses on a real ledger, and no loss on a copy that may be older than one.
