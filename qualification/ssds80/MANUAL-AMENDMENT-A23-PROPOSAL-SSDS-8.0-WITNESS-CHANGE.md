# Proposed amendment A23 — the old witnesses keep a change of witness set

**Status: proposed, revision 0. Not accepted, applied or authority to build.** Governing SSDP 7.2.1.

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
4. No loss or resolution is recorded on top of an unfinished change.

§23.1 is unchanged. No new record kind, record field, state, refusal code or key. What witnesses store gains one item. How a
reader qualifies a chain keeps its procedure; one point about unfinished changes is made explicit (E3).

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

**Why each clause.** Each was removed in turn from the model of §6, except where the table says otherwise:

| Clause | Without it |
|---|---|
| the notice | F-H-8 |
| old set first | a reader of the old set can call the entry before the change current while the new set already holds the change |
| recorded at every set on the way | after two changes, the second unfinished, a copy at the middle set still reads as current |
| nothing on top of an unfinished change | a copy records a loss at a set that never took effect, where no other copy looks |
| completion only while nothing conflicts | a restarted copy completes a change that a loss has already abandoned |
| an unfinished changing loss abandons nothing (E3) | finding F-H-4, shown on the code; the model reached it only once, in an earlier form |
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

> They hold Admission-signed checkpoints of entry digests, change notices and human-gated retirement statements, append-only per ledger; any participant may relay an authenticated checkpoint (read repair), which can complete a quorum but cannot forge one. A **change of witness set** is an entry that puts another set in force: a `WITNESS_SET_REDESIGNATION`, or a `LEDGER_LOSS` that re-establishes a set other than its chain's. Its **change notice** is that signed entry itself. A witness acknowledges a change only when it holds the notice as well as the checkpoint, and whoever relays the checkpoint of a change relays its notice. *[Amendment A23, <SD>.]*

**E2. C §23.3** (the same, with its format). Replace

> Witnesses retain every checkpoint they receive, append-only per ledger id. Any participant may relay an authenticated checkpoint it has seen to further witnesses (**read repair**); relaying can complete a quorum but cannot forge one.

with

> Witnesses retain every checkpoint they receive, append-only per ledger id. Any participant may relay an authenticated checkpoint it has seen to further witnesses (**read repair**); relaying can complete a quorum but cannot forge one.
>
> A **change of witness set** is an entry that puts another set in force: a `WITNESS_SET_REDESIGNATION`, or a `LEDGER_LOSS` that re-establishes a set other than its chain's. Its **change notice** is that ledger entry itself, in the canonical bytes whose digest is the checkpoint's `entry_digest`; it needs no further signature. It is written before the checkpoint. A witness acknowledges a change only when it holds both, and whoever relays the checkpoint of a change relays its notice. A notice is authentic when its entry's Admission signature verifies, as a checkpoint is; where the reader's chain does not know the approving human's key, the notice is followed all the same and the report says so. *[Amendment A23, <SD>.]*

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

> It is appended at `R + 1`, carries `obs = null`, and is admitted under the quorum it re-establishes (and the old one where reachable). The set it re-establishes is the set in force or an entirely new one. Where the gate followed change notices, the loss is held first by `q_a` witnesses of each other set they led to (§23.8), and each abandoned head is counted over the set that could have admitted it; where that set is not known, the head is at least possibly admitted. *[Amendment A23, <SD>.]*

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
> *A new set is entirely new.* It shares no witness with any set that the chain and the notices at hand declare, and each of its witnesses answers and holds nothing for the ledger. A witness is its location: a host may serve again at a new, empty one. *A change is written to the old set first.* No new witness receives it before `q_a` old ones hold it with its notice; where the old set is not reachable, those of it that answer hold it first. Admission gives the notice to every other old witness when it next reaches it. *[Amendment A23, <SD>.]*
>
> *Recovery follows the notices.* When a recovery record is prepared, and again before it is appended, the gate reads the copy's own set, then every set a notice found there names, and so on until no other is shown. Every head found is evidence.
>
> - A change its new set proves never admitted (§23.6) did not take effect. A change is passed over when a record shown admitted abandons it, or when another change shown admitted was appended directly after it.
> - If one last set remains, it is the set in force. If none does, the copy's own set still is. If more than one does, or a set that may be in force or was passed through does not give `r` answers, the gate refuses: naming a copy that holds the later entries (§23.8, first row) or waiting is the way. Only a human may state that such a set is lost. The record then says that continuity rests on that statement, an assumption beyond the fault model.
> - A `LEDGER_LOSS` or `FORK_RESOLUTION` is held by `q_a` witnesses of every set reached and not passed over or stated lost, the set in force last. The approving human is shown those sets.
> - A retirement found at any set reached refuses every recovery (§24.2).
>
> *An unfinished change comes first.* No `LEDGER_LOSS` or `FORK_RESOLUTION` follows a change of witness set that `q_a` witnesses of its new set are not shown to hold. After a crash, a change or a loss is completed only while nothing read at any of its sets conflicts with it or lies beyond it, unless its chain abandons that head. *[Amendment A23, <SD>.]*

**E8. M §21.3 and C §21.3, the same row in both** (what is stored where). Replace

> | witness checkpoints | authenticated checkpoints and retirement statements; digests only |

with

> | witness checkpoints | authenticated checkpoints and retirement statements, digests only; and change notices, each a whole ledger entry (§23.3) *[Amendment A23, <SD>.]* |

**E9. M §24.2 step 3 and C §24.2 step 3, the same text in both** (the breach inventory). Replace

> hosting retention and backups. Checkpoints contain digests only.

with

> hosting retention and backups. Checkpoints contain digests only; a change notice is a ledger entry, so each witness that holds one is a replica of that entry. *[Amendment A23, <SD>.]*

**E10. M §32.2** (the residual risk). Replace

> - Lost admitted history whose every copy, checkpoint and high-water mark is gone, with a stale product (§23.8); attestations that are wrong.

with

> - Lost admitted history whose every copy, checkpoint and high-water mark is gone, with a stale product (§23.8); attestations that are wrong.
> - A change of witness set made while the old set was not reachable (§23.8). Old witnesses that did not receive its notice and answer again later let an older copy read as current, until Admission reaches them with it; and where a human states a set lost that is not, two copies can read as current. A witness that was replaced is never put back into use. *[Amendment A23, <SD>.]*

**E11. C §32.2** (the same). Replace

> - Forgery by a holder of an Admission key or issue key; more than `f` faulty witnesses with control of the replica (§23).

with

> - Forgery by a holder of an Admission key or issue key; more than `f` faulty witnesses with control of the replica (§23).
> - A change of witness set made while the old set was not reachable (§23.8). Old witnesses that did not receive its notice and answer again later let an older copy read as current, until Admission reaches them with it; and where a human states a set lost that is not, two copies can read as current. A witness that was replaced is never put back into use. *[Amendment A23, <SD>.]*

**E12. Lifecycle lines (M front matter and STATUS block).** On acceptance: one `amendment_a23` line and one `AMENDMENT
A23` paragraph naming the decision, the checks and this proposal's blob, in the form of A22's.

**E13. G2 register (`workplans/active/SSDS-8.0-G2-SHADOW-D4-WORKPLAN.md`).** One row S-48, which binds the catalogue text
of E2 to E9 and E11 at step H1d: "Change notices and recovery across witness sets: catalogue §23.3, §23.4, §23.6,
§23.8, §21.3 and §24.2 as amended by A23. Owner: Ledger Store (`ledger`) for the notice, Admission for the gate."

## 5. What it asks of the build (H1d, not authorized)

- F60's "differs from the model in force" becomes "entirely new", and F61's order becomes old set first.
- F59's order of reading stands, with E3's rule that an unfinished changing loss abandons nothing (the known repair of F-H-4).
- HR16's refusals stay until H1d is built.
- H1d still owes the conditions of plan §3.3 that A23 does not decide: a way out for an interrupted change that can no longer be
  completed, and for an interrupted resolution whose named head an older set later shows admitted.
- H3's `GIT` witnesses need a place for notices.

## 6. Evidence

**On the code.** Eight probes on fixture ledgers at the base: the reproduction above; the same form of evidence for a change and
for an ordinary entry; kept witnesses; old witnesses silent at the restore; old witnesses silent at the change and
back later. They show the defect. The amended rule is not built, so no code shows the repair.

**In a model.** A small program separate from the product runs random sequences of up to 11 entries, changes, restored copies, losses,
crashes and restarts. As many witnesses as the class tolerates are silent or deny what they hold. After each step it
lists every version that any allowed set of answers lets a reader call current.

| Class | Rule of §4: runs, with two current versions | Of those, with a loss | Without the notice |
|---|---|---|---|
| `LOCAL_TRUST` | 82,924, none | 24,423 | 908 of 8,254 |
| `TEAM` | 21,877, none | 6,766 | 216 of 1,823 |
| `HARDENED` | 4,447, none | 808 | not run in this form; 35 of 1,584 in the brief's |

Earlier forms failed and were repaired: a loss recorded only at the first and last set (3 of 3,000 `TEAM` runs), and a
loss on top of an unfinished change (23 of 38,993 `LOCAL_TRUST` and 2 of 12,779 `TEAM` runs). The brief's own figures
came from shorter sequences that had not reached the second one.

**Not covered by the model:** kept witnesses; a change while the old set is not reachable; a set stated lost; a change
appended over a provisional entry; retirements; two homes running Admission at once, which the plan already excludes (F3).
It is evidence for the rule, not a proof, and says nothing about code.

## 7. Costs and alternatives

- Recovering an older copy needs the set in force to answer, or a human's statement that it is lost.
- Replacing one of three witnesses needs three new locations.
- The old witnesses' hosts learn the new set's locations and the approving human's key id, and a notice of a loss lists the
  heads it abandons. E8 and E9 state this.
- A change made while the old set is not reachable keeps the residual that E10 discloses.

The brief records the alternatives and why each was not chosen: kept witnesses, asking every earlier set for ever, a
successor ledger, narrowing the promise, and waiting.

## 8. Effect on the finding

If A23 is accepted, F-H-8 is answered in the Manual. It stays open in the code until H1d is built and qualified. Until then no
change of witnesses is made on a real ledger, and no loss is approved on a copy that may be older than one.
