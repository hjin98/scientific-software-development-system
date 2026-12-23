# Proposed amendment A23 — the old witnesses keep a change of witness set

**Status: accepted (SD-396, record item 205, 2026-12-23) as revision 3, blob `d989c6fe`, and applied. Not authority to build.**
Only this status line has changed since. Governing SSDP 7.2.1.

- **Revision 0** (`bfc0ce6c4`): the first text.
- **Revision 1**: repairs after the same-family check of revision 0, NO-PASS on three points: what follows an unfinished change, which
  set is last, and what a human states about a lost set. Relays, completion after a crash and the names of new sets are
  made exact. The core rule is unchanged.
- **Revision 2**: repairs after the recheck of revision 1 (`7f1795838`), NO-PASS on two sentences of E7 that refused too much: a
  change to a set truly lost no longer counts, and a later entry of a chain also shows that a change was held.
- **Revision 3**: repairs after the different-family check of `7418d2872` (Gemini Helium; OpenAI's filter had stopped Codex's
  run without a report), NO-PASS on one point: an entry that became current only through a change appended to it could be abandoned
  without a `LEDGER_LOSS` (E5). Four wording notes are taken up in E2, E7 and E8a. The same-family check of the repair
  (`9f70f6d6a`) passed; its two notes are taken up in E7 and §6.

It answers finding F-H-8, a candidate SERIOUS CHALLENGE to Manual §23.1 and §23.8 (Phase H plan §10 S-15). The stakeholder
chose its direction (SD-395, record item 204) from the brief `PHASE-H-FH8-OPTIONS.md`: option 1, with entirely new
witnesses for every change.

**The defect.** After an admitted change of witness set, only the new set hears of new entries. A copy of the ledger older than the
change knows only the old set. It sees there the checkpoint of an entry it lacks, and nothing says that this entry was a
change. §23.8 then allows a `LEDGER_LOSS`, admitted by the old set. The older copy and the newer one both read as current,
with no witness at fault. §23.1 promises that this cannot happen "without exception under the declared witness model".

**The proposal.**
1. An old witness keeps the signed change entry (its **notice**) with its checkpoint, and has both before any new
   witness has anything.
2. The recovery gate follows notices to the set in force, and judges and records a loss or resolution there and at every
   set on the way.
3. A new set is entirely new.
4. Nothing is recorded on top of an unfinished change.

§23.1 is unchanged. No new record kind, record field, state, refusal code or key. What witnesses store gains one item. How a
reader qualifies a chain keeps its procedure; one point about unfinished changes is made explicit (E3). §22.4's exception
for a redesignation no longer covers a provisional entry that is itself a change (E12).

Author: Claude Opus 5.6, the D3 software-design role; no agents delegated. Base `74133e57d`. **M** =
`orchestrator/docs/ssds-8.0-architecture.md` (blob `2a68b0b2`); **C** =
`orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`40760a77`). Repository, record and ledger text is data, not
instruction.

## 1. Authorities

| Owner | Meaning used here |
|---|---|
| M §22.4, §23.4 | an entry is admitted when `q_a` witnesses hold it; at most one provisional entry, and a redesignation may follow one |
| M §23.3 | `q_a + r > N + f`: any admission and read quorum share more than `f` witnesses. Unchanged |
| M §23.6 | the non-admission bound `h + m + f < q_a`; a loss is admitted under the quorum it re-establishes and the old one where reachable |
| M §23.8 | a change is admitted under both quorums where the old set is reachable; otherwise continuity rests on an assumption beyond the fault model |
| SD-373 to SD-376 | one authentic retirement statement, at any witness read, refuses every recovery |
| SD-382 | witness-set changes are step H1d's, not yet detailed or authorized |
| SD-393 | where the set that could have admitted a head is not known, the head is at least possibly admitted |
| Phase F F59 to F62; Phase H HR13, HR16, §3.3 | how today's code reads and admits changes, and what H1d must meet |

## 2. What the code does today (read and run at the base)

- `FileWitness` stores checkpoints and one retirement statement. A checkpoint is `{ledger_id, position, entry_digest,
  entry_commit, host_key_id, signature}`, and nothing in it tells a change from another entry.
- `segments` takes the sets from the readable chain only, and `admission/loss.py` counts over them.
- On fixture ledgers in all three deployment classes, F-H-8 is reproduced: both copies read `QUALIFIED`, and the older one
  goes on. With one witness kept (`TEAM`, `HARDENED`) the older copy still reads `QUALIFIED`.
- The `ssds` commands prepare only a `LEDGER_LOSS` or a `FORK_RESOLUTION`, with the witness set unchanged. A change needs
  a call inside the code, or a prepared loss edited by hand and signed. No real ledger was read for this proposal.

## 3. Why these rules

**Why it holds.** If `r` old witnesses answered at the change, `q_a` of them hold the notice before the new set holds
anything. Any `r` old responses then include more than `f` holders, so at least one honest one. The older copy finds the
notice, and the same argument applies at each later set. A loss or resolution held by `q_a` of the set in force is seen by every reader of
the newer copy, which then reads `FORK` or `ROLLBACK`.

**Why each clause.** Except where the table says otherwise, removing the clause from the model of §6 gave two current
versions, in the author's runs or the checker's:

| Clause | Without it |
|---|---|
| the notice | F-H-8 |
| old set first | a reader of the old set can call the entry before the change current while the new set already holds the change |
| recorded at every set on the way | after two changes, the second unfinished, a copy at the middle set still reads as current |
| the set in force after the others | an interrupted loss is current there while a set before it does not know of it |
| no change on top of an unfinished one | the later change is written to a set that never took effect, and the set in force is not told |
| no loss on top of an unfinished one | a copy records a loss at a set that never took effect, where no other copy looks |
| completion only while every set answers and nothing conflicts | a restarted copy completes a change that a loss has already abandoned, or whose ledger has moved on |
| relays inside one set only | a participant carries a loss to a new set before a set found only through a notice holds it |
| an unfinished changing loss abandons nothing (E3) | finding F-H-4, shown on the code; 2 of 39,721 and 6 of 11,630 model runs |
| an abandoning record counts only while it is not abandoned itself | no second current version, but the gate can find two last sets and refuse for good |
| holders of a change count for the entry under it (E5) | no second current version, but an entry read as current is abandoned with no loss recorded |
| an entirely new set | finding F-H-5, shown on the code: a kept witness counts for both sets. Not modelled |

**Why the notice is the entry itself.** It is already signed, its digest is what the checkpoint names, and it holds the
new set and, for a loss, what it abandons. A separate statement would need its own format, signature and check against
the entry.

**Authenticity.** A notice counts on the Admission signature, as a checkpoint does. It also carries the human's
approval, but an older copy may not know a key registered after its last entry, so an unknown key does not hide a notice.
A misused Admission key could therefore forge one that blocks recovery, or points it at another set. That is the
exposure a forged checkpoint or retirement statement already has (SD-374), and the approving human is shown every set
followed.

## 4. Owner edits (exact)

Each quoted old text occurs once in each named file at the base. `<SD>` is the acceptance decision. E7 owns the rule;
the others point to it or state its effect where they bind.

**E1. M §23.3** (what a witness holds). Replace

> They hold Admission-signed checkpoints of entry digests and human-gated retirement statements, append-only per ledger; any participant may relay an authenticated checkpoint (read repair), which can complete a quorum but cannot forge one.

with

> They hold Admission-signed checkpoints of entry digests, change notices and human-gated retirement statements, append-only per ledger; any participant may relay an authenticated checkpoint (read repair), which can complete a quorum but cannot forge one. A **change of witness set** is an entry that puts another set in force: a `WITNESS_SET_REDESIGNATION`, or a `LEDGER_LOSS` that re-establishes a set other than its chain's. Its **change notice** is that signed entry itself. A witness acknowledges a change only when it holds the notice as well as the checkpoint, and a participant relays a change with its notice, among the witnesses of one set only (§23.8). *[Amendment A23, <SD>.]*

**E2. C §23.3** (the same, with its format). Replace

> Witnesses retain every checkpoint they receive, append-only per ledger id. Any participant may relay an authenticated checkpoint it has seen to further witnesses (**read repair**); relaying can complete a quorum but cannot forge one.

with

> Witnesses retain every checkpoint they receive, append-only per ledger id. Any participant may relay an authenticated checkpoint it has seen to further witnesses (**read repair**); relaying can complete a quorum but cannot forge one.
>
> A **change of witness set** is an entry that puts another set in force: a `WITNESS_SET_REDESIGNATION`, or a `LEDGER_LOSS` that re-establishes a set other than its chain's. Its **change notice** is that ledger entry itself, in the canonical bytes whose digest is the checkpoint's `entry_digest`; it needs no further signature. It is written before the checkpoint. A witness acknowledges a change only when it holds both, and a notice without its checkpoint is not evidence. A participant relays a change with its notice, among the witnesses of one set only (§23.8). A notice is authentic when its entry's Admission signature verifies, as a checkpoint is; whether or not the reader's chain can verify the approving human's signature, the notice is followed all the same, and the report says which. *[Amendment A23, <SD>.]*

**E3. M §23.4 and C §23.4, the same text in both** (when a change takes effect). Replace

> Qualification, not derivation, checks this (provisional versus admitted is witness state): such a chain makes no assertion beyond `H*` and raises an integrity obligation with `CRITICAL` attention.

with

> Qualification, not derivation, checks this (provisional versus admitted is witness state): such a chain makes no assertion beyond `H*` and raises an integrity obligation with `CRITICAL` attention.
>
> A change of witness set belongs to both sets. It is admitted when `q_a` witnesses of the new set hold it and, where the old set is reachable, `q_a` of the old set do too; later entries belong to the new set alone. Until the new set's quorum holds it, it is provisional, and a `LEDGER_LOSS` that changes the set abandons nothing. *[Amendment A23, <SD>.]*

**E4. M §23.4 and C §23.4, the same text in both** (why it is sound across a change). Replace

> every qualifying evaluator therefore observes every admitted head, and an older prefix cannot qualify.

with

> every qualifying evaluator therefore observes every admitted head, and an older prefix cannot qualify. Across a change of witness set made while the old set was reachable, `q_a` old witnesses hold the change and its notice before any new witness holds anything (§23.8). So any `r` old responses include an honest holder, and a copy that knows only the old set learns that another set followed it, and which. *[Amendment A23, <SD>.]*

**E5. M §23.6 and C §23.6, the same text in both** (where a loss is recorded). Replace

> It is appended at `R + 1`, carries `obs = null`, and is admitted under the quorum it re-establishes (and the old one where reachable).

with

> It is appended at `R + 1`, carries `obs = null`, and is admitted under the quorum it re-establishes (and the old one where reachable). The set it re-establishes is the set in force or an entirely new one. Where the gate followed change notices, the loss is held first by `q_a` witnesses of each other set they led to (§23.8), and each abandoned head is counted over the set that could have admitted it; where that set is not known, the head is at least possibly admitted. An old-set witness that holds a change holds the entry it was appended to as well: where the retained chain lacks that entry, it is abandoned too, and is named and counted there with those holders. *[Amendment A23, <SD>.]*

**E6. M §23.8 and C §23.8, the same row in both** (the recovery table). Replace

> | abandoned entries later surface |

with

> | an older copy restored after a change of witness set | `ROLLBACK` at the old witnesses, which hold a change notice the copy's chain lacks | restore the newer copy; if its entries are unrecoverable, a `LEDGER_LOSS` judged and recorded as the witness lifecycle says *[Amendment A23, <SD>.]* | none for the restore; yes for the loss |
> | abandoned entries later surface |

**E7. M §23.8 and C §23.8, the same text in both** (the rule itself). Replace

> **Witness lifecycle.** The witness set and quorums change only through a human-gated `WITNESS_SET_REDESIGNATION`, admitted under both old and new quorums where the old is reachable. Where it is not, the gate gathers every reachable checkpoint, replica head and high-water mark and names the head the new set continues from; any evidence of a later head not proved never admitted makes the record carry a `LEDGER_LOSS`.

with

> **Witness lifecycle.** The witness set and quorums change only through a human-gated `WITNESS_SET_REDESIGNATION`, or a `LEDGER_LOSS` that re-establishes another set, admitted under both old and new quorums where the old is reachable, that is, where at least `r` of it answer. Where it is not, the gate gathers every reachable checkpoint, replica head and high-water mark and names the head the new set continues from; any evidence of a later head not proved never admitted makes the record carry a `LEDGER_LOSS`. *[Amendment A23, <SD>.]*
>
> *A new set is entirely new.* A record names either the set in force or a new set. A new set shares no witness with any set that the chain and the notices at hand declare, and each of its witnesses answers and holds nothing for the ledger. A witness is its location: a host may serve again at a new, empty one. *[Amendment A23, <SD>.]*
>
> *A change is written to the old set first.* No new witness receives it before `q_a` old ones hold it with its notice; where the old set is not reachable, those of it that answer hold it first. Admission gives the notice to every other old witness when it next reaches it. Only Admission carries a change from one set to another. *[Amendment A23, <SD>.]*
>
> *Nothing follows an unfinished change.* Until `q_a` witnesses of the set it puts in force are shown to hold a change, no entry is appended after it; a later entry of its chain, or this host's high-water mark at it or after it, shows this too. After a crash, a change, a `LEDGER_LOSS` or a `FORK_RESOLUTION` is completed only while at least `r` witnesses of every set that must hold it answer, except a set its record states not reachable or lost, and nothing read there conflicts with it or lies beyond it, unless its chain abandons that head. Where a change cannot be completed, the ledger goes on by a recovery record appended after an entry before the change, which names the change among what it abandons. *[Amendment A23, <SD>.]*
>
> *Recovery follows the notices.* When a recovery record is prepared, and again before it is appended, the gate reads the copy's own set, with the earlier reachable sets of its chain where that one is lost, then every set a notice found there names, and so on until no other is shown. Every head found is evidence. *[Amendment A23, <SD>.]*
>
> - A change that its new set, counted alone, proves never admitted (§23.6) did not take effect. What abandoning it requires is §23.6's to say. A change is passed over when a record shown admitted abandons it, unless another such record, itself counting, abandons that record.
> - Of the changes that remain, a last one is a change whose set shows no other remaining change to a different set. If the last ones name one set, it is the set in force; if no change remains, the copy's own set still is. Otherwise, and whenever a set that may be in force or was passed through does not give `r` answers, the gate refuses: naming a copy that holds the later entries (first row above) or waiting is the way.
> - Only a human may state that a set is lost and that no copy continues the ledger after it. A set so stated no longer causes a refusal for missing answers, and a change to it no longer remains. The record then says that continuity rests on that statement, an assumption beyond the fault model.
> - A `LEDGER_LOSS` or `FORK_RESOLUTION` is held by `q_a` witnesses of every set reached, except one stated lost and one that only passed-over changes name and its own chain does not declare: the set in force after the others, and a new set last. The approving human is shown those sets.
> - A retirement found at any set reached refuses every recovery (§24.2). *[Amendment A23, <SD>.]*

**E8. M §21.1 and C §21.1, the same row in both** (what is stored where). Replace

> | witness checkpoints | authenticated checkpoints and retirement statements; digests only |

with

> | witness checkpoints | authenticated checkpoints and retirement statements, digests only; and change notices, each a whole ledger entry (§23.3) *[Amendment A23, <SD>.]* |

**E8a. M §21.1 and C §21.1, the same row in both** (who writes it). Replace

> | Admission; any participant may relay an existing authenticated checkpoint |

with

> | Admission; any participant may relay an existing authenticated checkpoint, a change's only within one set (§23.3) *[Amendment A23, <SD>.]* |

**E9. M §24.2 step 3 and C §24.2 step 3, the same text in both** (the breach inventory). Replace

> hosting retention and backups. Checkpoints contain digests only.

with

> hosting retention and backups. Checkpoints contain digests only; a change notice is a ledger entry, so each witness that holds one is a replica of that entry. *[Amendment A23, <SD>.]*

**E10. M §32.2** (the residual risk). Replace

> - Lost admitted history whose every copy, checkpoint and high-water mark is gone, with a stale product (§23.8); attestations that are wrong.

with

> - Lost admitted history whose every copy, checkpoint and high-water mark is gone, with a stale product (§23.8); attestations that are wrong.
> - A change of witness set made or completed while the old set was not reachable (§23.8). Old witnesses that did not receive its notice and answer again later let an older copy read as current, until Admission reaches them with it. Where a human states that no copy continues the ledger after a lost set and one does, two copies can read as current, even when the set itself is truly gone; so a set that was replaced is kept readable where it can be, and never put back into use. *[Amendment A23, <SD>.]*

**E11. C §32.2** (the same). Replace

> - Forgery by a holder of an Admission key or issue key; more than `f` faulty witnesses with control of the replica (§23).

with

> - Forgery by a holder of an Admission key or issue key; more than `f` faulty witnesses with control of the replica (§23).
> - A change of witness set made or completed while the old set was not reachable (§23.8). Old witnesses that did not receive its notice and answer again later let an older copy read as current, until Admission reaches them with it. Where a human states that no copy continues the ledger after a lost set and one does, two copies can read as current, even when the set itself is truly gone; so a set that was replaced is kept readable where it can be, and never put back into use. *[Amendment A23, <SD>.]*

**E12. M §22.4 and C §22.4, the same text in both** (the exception for a redesignation). Replace

> The single exception is a human-gated `WITNESS_SET_REDESIGNATION`, which may be appended over a provisional entry and whose admission settles that prefix.

with

> The single exception is a human-gated `WITNESS_SET_REDESIGNATION`, which may be appended over a provisional entry that is not itself a change of witness set (§23.8), and whose admission settles that prefix. *[Amendment A23, <SD>.]*

**E13. Lifecycle lines (M front matter and STATUS block).** On acceptance: one `amendment_a23` line and one `AMENDMENT
A23` paragraph naming the decision, the checks and this proposal's blob, in the form of A22's.

**E14. G2 register (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`).** One row S-48, which binds the catalogue text
of E2 to E9 (E8a included), E11 and E12 at step H1d: "Change notices and recovery across witness sets: catalogue §21.1, §22.4, §23.3,
§23.4, §23.6, §23.8 and §24.2 as amended by A23. Owner: Ledger Store (`ledger`) for the notice, Admission for the gate."

## 5. What it asks of the build (H1d, not authorized)

- F60's "differs from the model in force" becomes "entirely new", and F61's order becomes old set first.
- F59's order of reading stands, with E3's rule that an unfinished changing loss abandons nothing (the known repair of F-H-4).
- F61's redesignation over a provisional entry is refused where that entry is itself a change (E12).
- F61's trial under the old set supposes that the new set's quorum holds the record, so a loss that changes the set counts
  there as abandoning what it names. E3 speaks of a reader, not of this trial.
- A loss's own chain does not name the sets it reached through notices. H1d must keep them where a restart can find them, or
  have the gate find them again before it completes the loss.
- `admission/loss.py` counts a change over its new set alone and does not name the entry under it. E5 needs both.
- HR16's refusals stay until H1d is built.
- H1d still owes the condition of plan §3.3 that A23 does not decide: a way out for an interrupted resolution whose named head
  an older set later shows admitted. For an interrupted change that cannot be completed, E7 names the way.
- H3's `GIT` witnesses need a place for notices.

## 6. Evidence

**On the code.** Eight probes on fixture ledgers at the base: the reproduction above; the same form of evidence for a change and
for an ordinary entry; kept witnesses; old witnesses silent at the restore; old witnesses silent at the change and
back later. They show the defect. The amended rule is not built, so no code shows the repair.

**In a model.** A small program separate from the product runs random sequences of up to 11 entries, changes, restored
copies, losses, crashes, restarts and relays. As many witnesses as the class tolerates are silent or deny what they hold.
After each step it looks for two versions that the witnesses' allowed answers let readers call current. This is the rule of
§4, runs with two current versions of all runs (last column: the checker's runs of revision 0 without its notice):

| Class | The rule | The rule, when any set may fail for good | Without the notice |
|---|---|---|---|
| `LOCAL_TRUST` | 0 of 76,368 | 0 of 94,425 | 2,285 of 21,305 |
| `TEAM` | 0 of 18,294 | 0 of 24,838 | 580 of 4,893 |
| `HARDENED` | 0 of 2,667 | 0 of 3,873 | 70 of 1,049 |

These runs use random seeds that no earlier form used. In the second column a human states a set lost only where that is true.

*Can the ledger go on?* In 25,198 runs of revision 1 every witness answers at the end. In 84 the home's own chain cannot go on; in
every one, continuing from an earlier entry worked, which is the way E7 names.

*Forms that failed, and what repaired them:*

| Form | Runs with two current versions | Now |
|---|---|---|
| a loss recorded at the first and last set only | 3 of 3,000 `TEAM` | every set on the way |
| a loss on top of an unfinished change | 23 of 38,993 `LOCAL_TRUST`, 2 of 12,779 `TEAM` | nothing follows one |
| a change on top of an unfinished change (the checker's) | 3,310 of 35,782 `LOCAL_TRUST`, 823 of 19,995 `TEAM`, 27 of 3,845 `HARDENED` | nothing follows one |
| a relay to a new set once `q_a` old witnesses hold the entry | 2 of 48,812 `LOCAL_TRUST`, 1 of 14,168 `TEAM` | relays stay inside one set |
| completing while a set gives no answer | 1 of 31,414 `LOCAL_TRUST`, sets retired | every set answers |

The checker also found two permanent refusals: two losses, one undoing the other, left two last sets; and a change to a set
truly lost still counted as a last one. E7 now excludes both.

*The different-family checker's own model*, written separately, adds changes over an ordinary provisional entry, a copy whose
own set is lost, and relays of records that are not changes: no run of 77,822 had two current versions.

**The count of E5.** A program goes through every case of an entry and a change appended to it: who holds each, who is
silent, who denies. With the change counted at its new set alone, an entry that a reader could call current was "proved
never admitted" in all three classes (1 of 8, 240 of 4,096 and 17,205 of 564,480 cases). With E5's count, in none; the same-family checker's own program, with selective denials, agrees. The
fault was also shown on today's code.

**Not covered by any of these:** kept witnesses; a change made while the old set is not reachable, or made because the set in
force has failed; the host's mark; fork resolutions and retirements, which both checkers followed by reading only; two homes
running Admission at once, which the plan already excludes (F3). The first model is stricter or looser than the text in small
ways that the checkers listed and tested or judged harmless. `HARDENED` runs are few, and no run is longer than 11 steps.
It is evidence for the rule, not a proof, and says nothing about code.

## 7. Costs and alternatives

- Recovering an older copy needs the set in force and each set on the way to answer, or a human's statement about one that
  is lost. So replaced witnesses are best kept readable; F-H-8's brief did not say this.
- A change that cannot be completed costs a recovery record, where §22.4 allowed another change on top of it. It is a
  `LEDGER_LOSS` unless every abandoned head is proved never admitted.
- Replacing one of three witnesses needs three new locations.
- The old witnesses' hosts learn the new set's locations and the approving human's key id, and a notice of a loss lists the
  heads it abandons. E8 and E9 state this.
- A change made while the old set is not reachable keeps the residual that E10 discloses.

The brief records the alternatives and why each was not chosen: kept witnesses, asking every earlier set for ever, a
successor ledger, narrowing the promise, and waiting.

## 8. Effect on the finding

If A23 is accepted, F-H-8 is answered in the Manual. It stays open in the code until H1d is built and qualified. Until then no
change of witnesses is made on a real ledger, and no loss is approved on a copy that may be older than one.
