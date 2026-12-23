# Amendment A24 — a recovery record leaves its notice at every witness set that must hold it

**Status: accepted (SD-400, record item 208, 2026-12-23) as revision 6, blob `92b863e5`, Part B included, and applied. Not authority to build.**
Only the title and this status line have changed since. Governing SSDP 7.2.1.

- **Revision 0** (`994e8d715`): the first text. The same-family check was NO-PASS on three sentences.
- **Revision 1**: E5 let through only heads that the record itself abandons, so one old, settled abandonment stopped every later change of witnesses; and it
  let a resolution go on after the head it abandons had been admitted. E6 now owns the exception, and E5 refers to it. E8 made a healthy ledger depend on sets
  that only settled losses name (new E12). The check's notes 1 to 6 are taken up (E13 is new). Part B is new: a limit that the check found, for a separate choice.
- **Revision 2**: the recheck of revision 1 (`5944ac5ff`) was NO-PASS on E12 and on Part B. A copy whose own set is gone overlooked a set that its own chain names. E12 now
  says where such a copy starts, and E6 that its redesignation is held there first. Part B also names relays, and E13 speaks of readers.
- **Revision 3**: the recheck of revision 2 (`1c1dad70b`) passed. One word of Part B, one cost in §5 and the figures of two mutants, run again to keep their outputs.
- **Revision 4**: the different-family check (Codex) of revision 3 (`9bfb45d51`) passed Part B and was NO-PASS on the rest. E5 and E8 gave two orders of writing for a loss that changes the set; E8 now
  gives the one order. E12 took an unfinished record of the copy's own chain for settled. E3 and the new E17 answer an older conflict that the check found: §22.4 let only
  a redesignation follow a provisional entry, and the accepted recovery gate also lets a loss or a resolution do so.
- **Revision 5**: the same-family check of revision 4 (`f917aa724`) passed. Only the reasons for E3 and three sentences of §4 changed, not an edit of §2.
- **Revision 6**: the recheck of revision 5 (`7805792a2`) passed. E7's exception now also covers the record's own chain, without which the sentence is false where that chain had left the lost set.
  The different-family confirmation (Codex) of `c4777561d` passed the amendment and Part B; one sentence of the reasons for Part B was then made exact. No edit of §2 changed after it.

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

One older sentence disagrees with what is accepted and built. §22.4 names a redesignation as the only record that may follow a provisional entry. The recovery gate also
lets a `LEDGER_LOSS` or a `FORK_RESOLUTION` follow the replica's provisional entry, this host's or another's (Phase F reading F50, Phase H readings HR11 and HR13).

**The proposal.**
1. A record that several sets must hold names them all, and leaves its signed entry at each, as a change does.
2. Between two sets, the writer reads again, and stops where something conflicts.
3. Nothing follows an unfinished change, loss or resolution. Each of the three may follow an ordinary provisional entry, whose admission it settles.
4. Four points of A23 are made exact: what a later entry shows, which notices the gate follows, when a redesignation may leave an unfinished change
   behind, and what the human states about a lost set.
5. Part B, a separate choice, discloses a limit that A24 does not cause and only partly closes.

§23.1 is unchanged. No new record kind, record field, state, refusal code or key: a record names its sets in an object that it references
by digest, as records already reference reports.

Author: Claude Opus 5.6, the D3 software-design role. An agent of the same family found the wider form of the defect while checking
step H1d's design; its reports are kept with the plan's evidence. Base `98b99c609`. **M** =
`orchestrator/docs/ssds-8.0-architecture.md` (blob `e2ef27a1`); **C** =
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`db5a8b87`). Repository, record and ledger text is data, not
instruction.

## 1. Why these rules

**Why it holds.** A23's argument now covers every record that several sets hold. The sets receive it one after another, each by a quorum that keeps
its notice, before it can be current at the last. A copy that qualifies at any of these sets reads `r` of its witnesses, so at least one honest
holder, and the checkpoint alone keeps it from reading as current. A copy that recovers there also finds the notice. Unless its own chain has settled the record, it learns every other set that must
hold it, and its new record is then held there too. The readers of the other side see that one and read `FORK` or `ROLLBACK`.

**Why one order.** Two sentences of A23 could be read as two orders for a loss that also changes the set: the old set first, or the set in force after the others. The sets passed through
must come before the set in force, because the record can become current there. "Old set first" was only ever meant against the new set, and E5 now says so.

**Why a loss or a resolution may follow a provisional entry (E3, E17).** The entry was decided by Admission against an admitted head, like the one under a redesignation, and the record's own quorum
settles both. A human chooses the chain that is kept, and the record names what is given up. The other way, which needs no edit here, is to step back to the last admitted entry and
name the provisional one as abandoned too. It would change accepted and merged behaviour. In the usual case another head speaks against the provisional entry, so either side can be the right one to keep; E3 leaves
that choice to the human, and the other way takes it away. This rule is older than F-H-10 and does not follow from it: accepting A24 decides it too.

**Why each clause.** What removing it leads to, and what shows it:

| Clause | Without it | Shown by |
|---|---|---|
| the notice of a loss or resolution, with its sets (E1, E2, E8) | the defect above | model, many runs (§4) |
| relays of such a record inside one set only (E1, E10) | a participant carries an unfinished loss to its last set before the sets on the way hold it | model, one run of 7,580, with an earlier form of the program |
| the second reading between two sets (E5) | two homes change the set at once | model (§4) |
| nothing follows an unfinished loss or resolution (E3, E6) | the sets it had to reach are never told | model (§4) |
| a head abandoned by an admitted record of the chain does not stop the writing (E6) | a ledger that ever took a loss can never change its witnesses | fixture ledgers |
| "shown admitted" there (E6) | an unfinished record's own abandonment lets a later one complete over evidence that speaks against both | argument only |
| a head abandoned by a resolution or a redesignation must still be proved never admitted (E5, E6) | an entry read as current is abandoned with no loss that names it | model (§4) and fixture ledgers |
| the redesignation is held by the sets reached (E6) | the copy with the abandoned change completes it when the old set answers again | model (§4) |
| a copy whose own set gives too few answers starts at every set its chain names (E12) | it changes its witnesses beside a current version that one of those sets shows | model (§4) and fixture ledgers |
| the redesignation made there is held by those sets first (E6) | a version still being written there never meets it | model (§4) |
| settled notices are not followed (E12) | every later recovery record needs answers from retired sets | read from the text; the model counted how often: 22,167 of 37,418 current `TEAM` ledgers |

**Why E12 may leave settled notices out.** A record in the copy's own chain was held at all its sets before anything followed it, and so was one that abandons another,
unless a human stated a set lost. So whoever goes on from one of those sets has met the copy's chain, and their record has reached the copy's own set too. While that set gives `r`
answers, it shows the record. Once it does not, the other sets are the only place left to look, and E12 looks there.

**What E6 adds about a later entry.** A23 says that any later entry of the chain shows a change was admitted. That is
right only for an entry that could not have been appended otherwise. E6 says which.

**What E6 adds about a redesignation.** Suppose a change reached its old set, that set was then destroyed, and the new set
shows that the change never took effect. A loss is refused, because nothing abandoned may have been admitted (§23.6). A resolution
cannot name another set. §23.8's row on lost witnesses already asks for a loss only on evidence of a later head "not proved never admitted", so a redesignation is
the record there. A redesignation has no list of abandoned heads. E6 says that it names them in the report it references.

**What E7 changes.** When a human states a set lost after a change that left it, the home at hand itself holds that change. "No copy continues the
ledger after it" would then be false, and nobody could sign it. The same holds where the chain that the record goes on from had itself left the set. The exception covers only that chain, and changes that the gate found and followed, whose sets must
answer or be stated lost too. It is a narrower promise by the human and no looser a rule for the gate.

## 2. Owner edits (exact)

Each quoted old text occurs once in each named file at the base. `<SD>` is the acceptance decision. §23.8 owns the rule.

**E1. M §23.3** (what a witness holds). Replace

> and a participant relays a change with its notice, among the witnesses of one set only (§23.8). *[Amendment A23, SD-396.]*

with

> and a participant relays a change with its notice, among the witnesses of one set only (§23.8). *[Amendment A23, SD-396.]* A **recovery notice** is the same for a `LEDGER_LOSS` or a `FORK_RESOLUTION` that must be held by a set its own chain does not put in force at its position: the signed entry, with the names of every set that must hold it. A change that further sets must hold carries those names too. A recovery notice is kept, acknowledged and relayed like a change notice, and *notice* means either. *[Amendment A24, <SD>.]*

**E2. C §23.3** (the same, with its format). Replace

> the notice is followed all the same, and the report says which. *[Amendment A23, SD-396.]*

with

> the notice is followed all the same, and the report says which. *[Amendment A23, SD-396.]*
>
> A **recovery notice** is the same for a `LEDGER_LOSS` or a `FORK_RESOLUTION` that must be held by a set its own chain does not put in force at its position. Such a record, and a change that must be held by more sets than the old one and the new one, names every set that must hold it, in order, in one object that the entry references by digest, with each set stated lost and every change that the gate found. Its notice is the entry's canonical bytes with that object; without the object it is no notice. A recovery notice is kept, acknowledged, authenticated and relayed like a change notice, and *notice* means either. *[Amendment A24, <SD>.]*

**E3. M §22.4 and C §22.4, the same text in both** (which records may follow a provisional entry, and which entries they may follow). Replace

> The single exception is a human-gated `WITNESS_SET_REDESIGNATION`, which may be appended over a provisional entry that is not itself a change of witness set (§23.8), and whose admission settles that prefix. *[Amendment A23, SD-396.]*

with

> The single exception is a human-gated `WITNESS_SET_REDESIGNATION`, `LEDGER_LOSS` or `FORK_RESOLUTION`, which may be appended over a provisional entry that is none of these three (§23.8), and whose admission settles that prefix. *[Amendments A23, SD-396, and A24, <SD>.]*

**E4. M §23.6 and C §23.6, the same text in both** (where a loss is recorded; §23.8 alone gives the order). Replace

> Where the gate followed change notices, the loss is held first by `q_a` witnesses of each other set they led to (§23.8),

with

> Where the gate followed notices, the loss is also held by the other sets they led to, and names those sets (§23.8) *[Amendment A24, <SD>.]*,

**E5. M §23.8 and C §23.8, the same text in both** (the order of writing). Replace

> *A change is written to the old set first.* No new witness receives it before `q_a` old ones hold it with its notice; where the old set is not reachable, those of it that answer hold it first. Admission gives the notice to every other old witness when it next reaches it. Only Admission carries a change from one set to another. *[Amendment A23, SD-396.]*

with

> *A change is written to the old set before the new one.* No new witness receives it before `q_a` old ones hold it with its notice; where the old set is not reachable, those of it that answer hold it before. Admission gives the notice to every other old witness when it next reaches it. A change, a `LEDGER_LOSS` or a `FORK_RESOLUTION` that several sets must hold is written to one set after another, in the one order given below (which sets hold a record), and only Admission carries it between them. The next set receives nothing until a reading of this one, made after the writes, shows its requirement met and no head that would stop a completion (next paragraph). *[Amendments A23, SD-396, and A24, <SD>.]*

**E6. M §23.8 and C §23.8, the same text in both** (what may follow an unfinished record). Replace

> *Nothing follows an unfinished change.* Until `q_a` witnesses of the set it puts in force are shown to hold a change, no entry is appended after it; a later entry of its chain, or this host's high-water mark at it or after it, shows this too. After a crash, a change, a `LEDGER_LOSS` or a `FORK_RESOLUTION` is completed only while at least `r` witnesses of every set that must hold it answer, except a set its record states not reachable or lost, and nothing read there conflicts with it or lies beyond it, unless its chain abandons that head. Where a change cannot be completed, the ledger goes on by a recovery record appended after an entry before the change, which names the change among what it abandons. *[Amendment A23, SD-396.]*

with

> *Nothing follows an unfinished change, loss or resolution.* Until `q_a` witnesses of the set in force after it are shown to hold a change, a `LEDGER_LOSS` or a `FORK_RESOLUTION`, no entry is appended after it; this host's high-water mark at it or after it shows this too, and so does a later entry of its chain that is itself shown admitted or is none of these three. After a crash, such a record is completed only while at least `r` witnesses of every set that must hold it answer, except a set it states not reachable or lost, and nothing read there conflicts with it or lies beyond it. Two kinds of head do not stop it: one that a record of its chain, shown admitted, abandons; and one that the record itself abandons, which must still be proved never admitted unless the record is a `LEDGER_LOSS`. Where it cannot be completed, the ledger goes on by a recovery record appended after an entry before it, which names it, and every head it named or left behind, among what it abandons. A redesignation made while fewer than `r` witnesses of the set in force answer is also held by the other sets reached, as a loss would be. It may leave later heads behind if every one in evidence is proved never admitted, and may so replace an unfinished record; it names those heads in the report it references, and abandons them. *[Amendments A23, SD-396, and A24, <SD>.]*

**E7. M §23.8 and C §23.8, the same text in both** (what a human states about a lost set). Replace

> - Only a human may state that a set is lost and that no copy continues the ledger after it.

with

> - Only a human may state that a set is lost and that no copy continues the ledger after it, except the chain that the record itself goes on from and the changes that the gate found and followed, which the record names. *[Amendment A24, <SD>.]*

**E8. M §23.8 and C §23.8, the same text in both** (which sets hold a record, in which order, and how a gate learns of them). Replace

> the set in force after the others, and a new set last. The approving human is shown those sets.

with

> first the others, then the set in force before the record, and a new set last. A change of witness set that several sets must hold follows the same order. The approving human is shown those sets. Where the record's own chain does not give exactly those sets, the record names them, and each of them keeps its notice, from which a recovery gate learns of the others. *[Amendment A24, <SD>.]*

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

**E12. M §23.8 and C §23.8, the same text in both** (where the gate starts, and which notices it follows). Replace

> the gate reads the copy's own set, with the earlier reachable sets of its chain where that one is lost, then every set a notice found there names, and so on until no other is shown. Every head found is evidence. *[Amendment A23, SD-396.]*

with

> the gate reads the copy's own set, then every set a notice found there names, and so on until no other is shown. Every head found is evidence. A notice is not followed where its entry is settled: in the copy's own chain and shown admitted, or abandoned by a record of that chain that is shown admitted. Every set that an unfinished record names, which the new record replaces, is reached. So a healthy ledger depends on no set that only settled entries name. Where fewer than `r` witnesses of the copy's own set answer, the gate also starts at each other set that an entry of its chain puts in force or names. Such a set is reached if `r` of its witnesses answer. If fewer do, what they show is still evidence, and their silence refuses nothing unless a notice that is followed names the set. *[Amendments A23, SD-396, and A24, <SD>.]*

**E13. M §23.4 and C §23.4, the same text in both** (a redesignation can now abandon heads too). Replace

> Until the new set's quorum holds it, it is provisional, and a `LEDGER_LOSS` that changes the set abandons nothing. *[Amendment A23, SD-396.]*

with

> Until the new set's quorum holds it, it is provisional, and a reader takes nothing as abandoned by it. *[Amendments A23, SD-396, and A24, <SD>.]*

**E17. M §23.4 and C §23.4, the same text in both** (the same exception, where a reader meets it). Replace

> except a human-gated `WITNESS_SET_REDESIGNATION` appended over a provisional entry (§22.4).

with

> except a human-gated `WITNESS_SET_REDESIGNATION`, `LEDGER_LOSS` or `FORK_RESOLUTION` appended over a provisional entry (§22.4). *[Amendment A24, <SD>.]*

**E14. Lifecycle lines (M front matter and STATUS block).** On acceptance: one `amendment_a24` line and one `AMENDMENT
A24` paragraph naming the decision, the checks and this proposal's blob, in the form of A23's.

**E15. G2 register (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`).** Row S-48 gains "and by A24", at step H1d. No new row:
the owners are the same.

### Part B, a separate choice

A24 stands without this edit; this edit can be accepted only together with A24, whose E5 makes "the last set" true. The limit is older than A24 and also exists where only one set is involved. The checker showed it on fixture ledgers (`TEAM`, `HARDENED`),
with entries and checkpoints written directly in the order of the race; no two live homes were run. For heads counted at an earlier set A24 closes it (E5).
At the last set a reading after the writes comes too late: the record is admitted by then. A rule for readers would not repair that: a participant may lawfully complete the abandoned
entry long after, and would then break a healthy ledger. If this edit is not accepted, finding F-H-11 (plan §7) stays open as a challenge to §23.6.

**E16. M §32.2 and C §32.2, the same text in both** (PART B, a separate choice: a limit older than A24). Replace

> so a set that was replaced is kept readable where it can be, and never put back into use. *[Amendment A23, SD-396.]*

with

> so a set that was replaced is kept readable where it can be, and never put back into use. *[Amendment A23, SD-396.]*
> - A head can be counted as never admitted while a home that had begun to write it goes on, or a participant relays it (§23.6). If its quorum is so completed at the last set that must hold a `FORK_RESOLUTION`, after the last reading there and before the resolution's own quorum, the head can be read as current for a while and is then abandoned without a `LEDGER_LOSS`. A copy that holds it then no longer reads as current; two versions do not both read as current. *[Amendment A24, <SD>.]*

## 3. What it asks of the build (H1d, not authorized)

- The scope object of plan reading HR24 becomes the object of E2, and the witness keeps it in the notice's file.
- The reader of §23.4 raises no `CRITICAL` flag over a loss or a resolution on a provisional entry (E17), as today over a redesignation.
- HR20 reads each set again and looks for conflicts, not only for holders. It also reads each set before writing to it, which narrows Part B's window.
- HR21's "nothing follows" and HR25's stepping back follow E6; HR22 reaches the sets a recovery notice names.
- A set reached only through such a notice must answer like any other, or be stated lost; a settled notice reaches none (E12).
- HR22 starts at every set the copy's chain names where its own set gives too few answers.

## 4. Evidence

**On the code.** Nothing of A23 or A24 is built. Today's readers show the end state of E5's last condition as §1 says, from entries and checkpoints written directly in the order of the race; no two live homes were run. On fixture ledgers the checker showed on today's code that the loss and the
redesignation of E6's last case are both refused, and that a stray copy of the abandoned change makes the new set read `FORK`.

**In a model.** A23's program, extended with this rule, records after an earlier entry, sets lost for good or silent, relays of any entry inside one
set, and writers that go on late. It starts from random states and from six scenes: the defect above, the same defect settled and its first set then destroyed, the unfinished loss, the change with a destroyed old set, two
changes at once, and a change judged by another home while its own goes on. A run fails when two versions read as current, or when a resolution or a redesignation that is current
abandons an entry that once read as current and no loss of its chain names it. Failures, of all runs:

| Class | The rule, mostly with late writers | Heads not judged again (E5, E6) | A copy without its own set reads only sets its chain put in force (E12) | No second reading, two changes at once |
|---|---|---|---|---|
| `LOCAL_TRUST` | 0 of 106,044 | 56 of 6,404 | 2,690 of 14,194 | 950 of 8,280 |
| `TEAM` | 0 of 33,238 | 8 of 2,184 | 1,541 of 7,625 | 286 of 1,974 |
| `HARDENED` | 0 of 4,017 | 1 of 217 | 399 of 2,101 | 12 of 129 |

The columns *The rule* and *A copy without its own set* are from revision 2's program, the second of them with revision 1's rule put back; *Heads not judged again* is from revision 1's and *No second reading* from revision 0's. Those two had shown no two current versions in 235,132 and
246,851 runs of their rules, and did not contain the scene of E12. In one of the 235,132 a current entry was abandoned without a loss, at the last of two sets: Part B's limit. Later runs met it
in `LOCAL_TRUST` too. Three runs of revision 2's program first showed two current versions after a human's statement that a set is lost had become false, which §32.2 discloses;
the program now leaves such steps out, and the runs in the table were made after that (the outputs of those three were not kept). A redesignation that leaves heads behind (E6) is reached there mostly in the scene with the destroyed old set (7,935 `LOCAL_TRUST`, 1,752 `TEAM` and 130 `HARDENED` runs), and in some runs from random states; in E12's scene an unsettled head always led to a loss or a refusal. *With the redesignation of E12's case not held by the sets reached:* 85 of 20,178 `LOCAL_TRUST`, 33 of 11,097 `TEAM` and 6 of 2,831 `HARDENED`.

*Without the notice of a loss (A23 as it stands):* with a late writer, 112 of 6,671 `LOCAL_TRUST` runs of revision 1's program; in earlier ones, 1,565 of 8,099 `TEAM` and 7,290 of 28,898 `LOCAL_TRUST` runs by the checker, and 11 of 338
`HARDENED` runs by the author. With relays only, 135 of 3,908 `TEAM` runs. *With a record over an unfinished loss:* 21 of 9,455 `TEAM` and 62 of 11,955 `LOCAL_TRUST`.
*With the redesignation not held by the sets reached:* 1,931 of 4,407 `TEAM`.

A23's own model had relays and did not find the defect. It drew operations at random, and the sequence is rare unless a run starts close to it.

The scene with the destroyed old set was not combined with later losses of sets. The checker ran that: where the old set was gone for good, 0 of 28,249 runs failed. Where it had only been silent and came
back without the redesignation, and the other set that held it was then destroyed, two versions read as current (300 of 94,161 runs in all): §32.2's first limit.

**Not covered:** the host's mark, statuses other than *proved never admitted*, retirements, entries
whose bytes are lost, a human's false statement, a change made while the old set only seems lost, and
two homes writing the *same* set in turns, which is modelled only between stages. `HARDENED` runs are few. It is evidence for the rule, not a proof, and says nothing about code.

## 5. Costs and alternatives

- A recovery that touched several sets leaves its entry at each: their hosts learn the abandoned heads and the other sets' locations. E9 and E11 say so.
- A later recovery from a copy that does not yet hold or abandon that entry must reach all its sets, or have a human state one lost.
- Where a copy's own set is gone, each other set that its chain names and that gives `r` answers must also be able to take the new record. A replaced set that is kept
  read-only blocks it, until its witnesses are made writable or taken off, which hides what they show.
- An unfinished loss or resolution can no longer be settled by a redesignation over it. A new recovery record takes its place, a loss
  with its boundary unless every abandoned head is proved never admitted.
- *Alternatives.* Allowing relays of admitted changes only, as the plan's revision 56 proposed: it does not stop a late writer. Always
  asking every earlier set of a copy's chain: in the model it still left 3 of 6,558 runs. Accepting the defect as a disclosed limit:
  §23.1's promise would then need an exception.

## 6. Effect on the findings

If A24 is accepted, F-H-10 is answered in the Manual. It stays open in the code until H1d is built and qualified. Until then the advice of A23 §8 stands: no
change of witnesses on a real ledger, and no loss on a copy that may be older than one. F-H-11 is Part B's.
