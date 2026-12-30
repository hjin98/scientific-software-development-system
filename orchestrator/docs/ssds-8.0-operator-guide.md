# SSDS ledger operator guide

You need Python 3.11 or newer with the Scientific Software Development System
(SSDS) installed in it: `pip install ./orchestrator` from a checkout, as the
[Core user guide](core-user-guide.md) describes. That gives you the `ssds`
command. Run the scripts below from the checkout with the same Python. `REPO`
is the absolute path to the product repository, `LEDGER` is the ledger ID, and
`KEY` is your OpenSSH Ed25519 private key, with public key `$KEY.pub`.

The **home** is the private data directory set by the absolute path in
`SSDS_HOME` (default `~/.ssds`). The **ledger** is a chain of signed entries in
a local Git repository, the working copy SSDS uses to admit records. The
**head** is the last entry of a chain. A **witness** stores signed checkpoints
that identify entries and also holds notices about witness changes and
retirement. The **mark** remembers the last head the home qualified. The
**pin** identifies the first entry of this ledger, its **genesis**. Save the
admitted genesis entry digest in your operator records so a new home can
identify the right ledger.

| Class | Stores (`N`) | Needed to admit (`q_a`) / to read (`r`) | Assumption and tolerance |
| --- | ---: | ---: | --- |
| `LOCAL_TRUST` | 1 | 1 / 1 | A separate medium under the same user survives a rollback of the ledger copy. The witness must answer and be trustworthy (`f=0`). |
| `TEAM` | 3 | 2 / 2 | Three separate administrative controls. One store can be unavailable. The design assumes truthful witnesses (`f=0`). |
| `HARDENED` | 4 | 3 / 3 | At most one store can be faulty or unavailable in total (`f=1` faulty). Three stores are needed for each quorum. |

A **quorum** is the number of stores needed for a read or admission. Stores
on one computer can protect against a lost copy. Losing that computer can take
all of them. Keep an independent backup. Verify media and administration yourself.

## Begin a ledger

Make an empty bare Git repository for each Git witness. Use private, dedicated
stores outside the product repository and home. Verify the stores are reserved
for SSDS. An empty bare product repository looks the same to SSDS.

```sh
git init --bare --template= /srv/ssds-witness/w1.git
git init --bare --template= /srv/ssds-witness/w2.git
git init --bare --template= /srv/ssds-witness/w3.git
```

In each store, also run these two. SSDS recommends the settings and does not
check them. They stop only pushes that rewrite or delete history.

```sh
git -C "$STORE" config receive.denyNonFastForwards true
git -C "$STORE" config receive.denyDeletes true
```

A checkpoint counts as stored once SSDS has written it into the store on this
computer. SSDS never rewrites or deletes one, but another program running
under your account could.

Save a witness set like this in `$WITNESSES`. Use the absolute paths of your
stores. Omit `--witnesses` to use the default `LOCAL_TRUST` file witness in the
SSDS home; whoever loses that home loses the witness with it. A `FILE` witness
serves only `LOCAL_TRUST`. Use local `GIT` stores for the other classes. This
build cannot reach `LOG` witnesses.

```json
{
  "class": "TEAM",
  "N": 3,
  "q_a": 2,
  "r": 2,
  "f": 0,
  "witnesses": [
    {"id": "w1", "kind": "GIT", "location": "/srv/ssds-witness/w1.git"},
    {"id": "w2", "kind": "GIT", "location": "/srv/ssds-witness/w2.git"},
    {"id": "w3", "kind": "GIT", "location": "/srv/ssds-witness/w3.git"}
  ]
}
```

```sh
python3 orchestrator/scripts/shadow_genesis.py --repository "$REPO" --ledger-id "$LEDGER" \
  prepare --baseline "$BASELINE" --public-key "$KEY.pub" --witnesses "$WITNESSES"
```

Use the intended starting commit as `BASELINE` (default `HEAD`). Preparation
prints a validation report, a proposal digest, and an approval file. It
publishes nothing. Check the baseline, subjects, and starting modes in the
report and verify the key and witnesses in the proposal beside it. Confirm
the ledger ID was never used, the intended media are mounted, and the stores
serve SSDS alone. Fix any refusal before signing.

Set `MESSAGE` to the printed approval file. Sign it and admit it from the home
that prepared it.

```sh
ssh-keygen -Y sign -f "$KEY" -n ssds "$MESSAGE"
python3 orchestrator/scripts/shadow_genesis.py --repository "$REPO" --ledger-id "$LEDGER" \
  admit --signature "$MESSAGE.sig"
```

Record the admitted entry digest. The earlier digest identifies the unsigned
proposal.

Back up the home's own signing key now, in a private place:
`$SSDS_HOME/keys/admission/$LEDGER.ed25519`. No copy of the ledger holds it.
Without it you can still read and restore the ledger, but never add to it or
recover it with a signed record.

If interrupted, keep the prepared files and the home's signing key.
Repeat `admit` with the same signature. If the baseline still needs to be
imported and is missing, put the exact commit back in the source repository
and retry. A ledger repository left by an interrupted attempt blocks another
preparation. If admission appears complete, check `status`.

## Read the ledger

```sh
ssds status --ledger "$LEDGER" --repository "$REPO"
```

Read `qualification`, `head`, `current_assertion`, and
`assertion_withheld`. The read can update the home's mark and pin. Exit 0
means a current view, exit 1 means it was withheld, and exit 2 with a refusal
on stderr means you should fix the named problem and retry.

| Qualification | What to do |
| --- | --- |
| `QUALIFIED` | The shown head has the required witness support and covers the observed checkpoints and the mark. Use it if `current_assertion` is true. Check `assertion_withheld` if it is false. A provisional entry is a later entry whose admission is unfinished. Check `provisional` and `critical` before proceeding. |
| `FORK` | The evidence conflicts about which chain the ledger follows. Find copies and reconnect witnesses. Choose the recovery kind only after seeing what each side may have admitted. |
| `ROLLBACK` | A checkpoint or the mark shows an entry later than this copy. Find a copy that reaches it and restore. If the later entries cannot be recovered, inspect a loss preparation. |
| `UNQUALIFIED` | SSDS cannot establish a current head. Check for missing or unreadable witnesses, an unreadable retirement statement, or a missing copy or readable genesis. Bring back the original media and reread. Restore a missing copy from a verified one. If every store is there, an interrupted entry may be the cause: run an ordinary start (below). If `assertion_withheld` says that this SSDS does not read an entry's schema version, use the newer SSDS that wrote it; do not restore or recover over it. |
| `INTEGRITY_HALT` | The reader found a faulty entry. Keep the evidence. Use a sound copy if possible. If you must leave entries behind, review a recovery from an earlier sound entry. |
| `RETIRED` | This ledger has ended. Follow the recorded successor, if appropriate. |
| `BEHIND` | A read-only copy is shorter than the observed history. Fetch a newer copy and recheck. This label is for copies that cannot admit entries. The local `status` command uses `ROLLBACK` for that condition. |

An **ordinary start** finishes an interrupted entry. It also records the new
commits of the branch that the ledger observes, if there are any.

```sh
ssds admission serve --ledger "$LEDGER" --repository "$REPO" --observed-ref "$BRANCH"
```

`witness_set` describes the set in force at the qualified head, with its
class, counts and assumptions. `established: false` means the deployment
assumptions were unverified. `null` means there is no set to show at a
qualified head. A provisional witness change leaves the previous set in force.

## Restore a lost or older copy

```sh
ssds admission restore --ledger "$LEDGER" --from "$COPY"
```

Use the absolute path to a ledger repository or its clone as `COPY`. Restore
uses its ledger head. To select an entry, give its full Git commit ID with
`--head`. Restore needs no signature or product repository and newly abandons
no history. It reports the restored head, entries gained or dropped from the
copy, and the state. It keeps a replaced damaged repository under another name.

```sh
ssds admission restore --ledger "$LEDGER" --from "$COPY" --genesis "$GENESIS"
```

Use this form when the lost or damaged copy's home has no genesis pin,
including a fresh home with neither pin nor mark. Use the genesis **entry
digest** from your own records as `GENESIS`. Stop using the old home if a
new one takes over. If restore would have to abandon history, find a more
complete copy or use the kind of signed recovery the refusal calls for.
Check the report and run `status` before relying on the restored ledger.

## Recover with a signed record

```sh
ssh-keygen -lf "$KEY.pub"
```

Put `human:` before the displayed `SHA256:…` fingerprint and use that as
`ACTOR`. Use the key authorized for the recovery shown. Stop other writers
while you prepare and sign. Let an ordinary start finish an interrupted entry
if SSDS says it can. Prepare one of the following records.

```sh
ssds admission recover FORK_RESOLUTION --ledger "$LEDGER" --actor "$ACTOR" \
  --from "$COPY" --head "$ENTRY"
ssds admission recover LEDGER_LOSS --ledger "$LEDGER" --actor "$ACTOR" \
  --from "$COPY" --genesis "$GENESIS"
ssds admission recover WITNESS_SET_REDESIGNATION --ledger "$LEDGER" --actor "$ACTOR" \
  --witnesses "$WITNESSES"
```

Use `FORK_RESOLUTION` if every entry you would abandon was proved never admitted.
Use `LEDGER_LOSS` if one was admitted or may have been. Look for complete copies
and working witnesses first. Use `WITNESS_SET_REDESIGNATION` to change witnesses
on the local chain. Any entries it abandons must be proved never admitted.

- Omit `--from` and `--head` to continue from the local last entry when the
  gate allows it. With `--from`, use a copy of this ledger. `--head` selects
  the full Git commit ID of the entry to keep. The default is the source's
  ledger head. A redesignation takes no external source.
- Give a new set in `--witnesses` for a redesignation or when a loss must
  replace the witnesses. Check that every new store answers, serves only
  SSDS, and has no entries for this ledger. Restore access to any set that
  still has to hold the record.
- Use `--genesis` when recovering a lost or damaged copy in a home without its
  pin. Supply the same independently recorded digest at preparation and admission.

To step back on the local chain, use `--head` without `--from`. Use the
sound entry before the faulty or unfinished part that the refusal points to.
A step back can drop an unfinished recovery and the entries after the
selected head. Let an ordinary start finish that recovery if it still can.
Add `--lost` only when you can make the statement SSDS asks for. It takes
the digest of a witness set or of the entry that named it if the set is
gone for good. For an unreadable entry it takes that entry's digest and
states that no copy continues after it. Repeat the option for each digest.

```sh
ssds admission recover LEDGER_LOSS --ledger "$LEDGER" --actor "$ACTOR" \
  --head "$ENTRY" --lost "$LOST_SET_ENTRY" --lost "$UNREADABLE_ENTRY"
```

Check the summary and report for the point to keep, the entries left behind
and their admission status, and any faults or unreadable entries. Check silent
witnesses, which sets must hold the record, witness changes, retirement
evidence, your loss statement, and controls undone, including key changes.
Preparation leaves the proposed change unapplied. Missing copies and silent
witnesses limit what it can show.

Set `DIR` to the printed directory and sign when you approve. Preparation and
admission both need the home's original signing key. If SSDS reports it
missing, put the file back from your backup.

```sh
ssh-keygen -Y sign -f "$KEY" -n ssds "$DIR/request-message.txt"
```

Use the corresponding admission form. Include `--genesis` if you used it to
prepare.

```sh
ssds admission recover --ledger "$LEDGER" --admit "$DIR"
ssds admission recover --ledger "$LEDGER" --admit "$DIR" --genesis "$GENESIS"
```

If you used `--from`, admit the record before you run any other command on this
ledger. An ordinary start may otherwise finish an interrupted entry of the
local copy. The gate rechecks the record under lock. If the situation changed
enough to refuse the signed record, read a fresh summary before signing again.
After admission, check status and which controls are in force. Keep replaced
witnesses readable, and never use them again for any ledger. An older copy
finds the change there. If they were silent, an old copy can still appear
current until Admission writes the change to them. Abandoned entries stay out
of current history even if found again. A loss can undo changes to controls and
withhold earlier decisions. Review those decisions again or use an authorized
continuity judgment backed by evidence.

## A security incident

**Rotate or revoke exposed credentials at once.** Work with the security
owner. Open the incident with a registered human key. Use a label, place, or
digest for the exposure and keep the sensitive value out of the file.

```sh
ssds admission incident --ledger "$LEDGER" open --actor "$ACTOR" --exposed "$EXPOSED"
ssh-keygen -Y sign -f "$KEY" -n ssds-incident "$DIR/request-message.txt"
ssds admission incident --ledger "$LEDGER" --admit "$DIR"
ssds admission incident --ledger "$LEDGER" show
```

For each signing command, set `DIR` to the printed preparation directory and
read the message before signing. An opening uses the last admitted entry by
default. If this copy cannot establish it, use `--at` with a readable entry and
check the warning about what this host can prove.

Reading continues. Admission can finish an interrupted entry or an owed
publication, absorb a branch move without a request, and admit a key change,
redaction notice or recovery under its own rules. Other requests stay undecided
and can be given again after closing. Dispatcher passes stop at the first
waiting request and keep it in the journal. Retirement ends work on the old
ledger. An exposed Admission key can still act outside the halt. Use a fresh
start for that key.

A human chooses the outcome. Inventory the ledger copies, witnesses that hold
notices, remotes, mirrors, forks, clones, CI and harness caches, host retention
and backups. Weigh which records and evidence a purge would lose, what future
judgments need them, and what can be kept privately. A person attests to the
credential changes, inventory, weighing and document custody.

- **ROTATED.** Keep history. If a notice can name the exposed objects, prepare
  it with the `REDACTION_NOTICE` command below and set `POSITION` to the admitted
  notice's entry position. Use a fields file with an `objects` list of stored
  digests. A notice alone leaves the halt in place.
- **RETIRED.** Settle the old head first. Use an ordinary start or the applicable
  recovery above to admit a provisional entry or establish that it was never
  admitted. If the value sits in protected `main` history, create a new product
  repository before the new ledger and archive or restrict the old repository.
  Keep protected history intact. Follow [Begin a ledger](#begin-a-ledger) for a
  fresh genesis with new human keys and no exposed keys. Carry over no records,
  judgments or ledger objects. Make each judgment afresh. Once the new ledger
  qualifies, follow [Retire the ledger](#retire-the-ledger). Send no request to the
  new ledger until the old retirement statement is held by `q_a` witnesses.
  If retirement cannot be completed, the stakeholder decides whether the new
  ledger can start and how every host will be kept from using the old one.
  A replacement that preserves the old derived state is postponed.
- **ERROR.** Explain why nothing was exposed.

For an exposed human key, arrange a replacement before declaring the old key
compromised, especially when it is the only human key. Prepare the appropriate
`KEY_LIFECYCLE` fields for registration or rotation, then for compromise. Hold
the observed branch steady while signing either kind of lifecycle record.
Prepare and sign again if the branch or ledger moves.

```sh
ssds admission lifecycle KEY_LIFECYCLE --repository "$REPO" --ledger "$LEDGER" \
  --observed-ref "$BRANCH" --actor "$ACTOR" --fields "$FIELDS"
ssds admission lifecycle REDACTION_NOTICE --repository "$REPO" --ledger "$LEDGER" \
  --observed-ref "$BRANCH" --actor "$ACTOR" --fields "$FIELDS"
ssh-keygen -Y sign -f "$KEY" -n ssds "$DIR/request-message.txt"
ssds admission lifecycle --repository "$REPO" --ledger "$LEDGER" --admit "$DIR"
```

Set `OPENING` to the opening file digest shown by the command. For rotation
with no notice, leave out `--record "$POSITION"`. For retirement use the admitted
retirement entry's position. Sign and admit the closing using the same
`ssds-incident` signing and intake commands as for the opening.

```sh
ssds admission incident --ledger "$LEDGER" close --actor "$ACTOR" --opening "$OPENING" \
  --outcome ROTATED --record "$POSITION" --account "$ACCOUNT"
ssds admission incident --ledger "$LEDGER" close --actor "$ACTOR" --opening "$OPENING" \
  --outcome RETIRED --record "$POSITION" --document "$DOCUMENT"
ssds admission incident --ledger "$LEDGER" close --actor "$ACTOR" --opening "$OPENING" \
  --outcome ERROR --account "$ACCOUNT"
```

Keep the opening and closing. Put the inventory, retention weighing and what
yields in the account or a private document named by digest. For a fresh start
this includes continuity, the old derived state, reproducibility, checkpoints
and confidentiality of copies outside your control. Keep the new ledger
private until it validates. Retire the old high-water marks after
confirming quorum.
Request a purge only after closing. Carry it out only with explicit
authorization for that operation. Declare old clones invalid for SSDS use and
include controlled replicas, host garbage collection and backups in the
request. A fresh start cannot remove leaked copies.

Take the signed opening in through the command on every host that admits work.
Sign the closing anew on the second host or put it there by hand. Stop all
SSDS commands on the host before putting a closing or backup in place by
hand. An append already under way can finish during a hand copy. Back up the
whole incident directory, including lapse marks. A host without these files
has no local halt.

A damaged or unreadable file keeps the halt in place. Restore a good copy if
the bytes cannot be read at all. If a closing has lapsed because its entry was
lost or its signer was declared compromised, sign a new closing at the last
admitted entry with a key still in force. Review the proposed replacements
and supply `--replaces` for a known damaged or lapsed file if needed. A kept
lapse survives a later recovery that removes its cause.

## Retire the ledger

```sh
ssds admission lifecycle LINEAGE_RETIREMENT --repository "$REPO" --ledger "$LEDGER" \
  --actor "$ACTOR" --successor "$SUCCESSOR"
```

Use a qualified successor in this home with no human key from the old ledger.
Set `DIR` to the printed preparation directory and `MESSAGE` to its
`request-message.txt`. Check the ledger, position, and successor before signing.

```sh
ssh-keygen -Y sign -f "$KEY" -n ssds "$MESSAGE"
ssds admission lifecycle --repository "$REPO" --ledger "$LEDGER" --admit "$DIR"
```

Check the successor's state separately. If the old head moved, prepare a fresh
approval at a settled head. An admitted record can report
`retirement_at_quorum: false`. Leave the successor idle, restore contact with
the old witnesses and run an [ordinary start](#read-the-ledger) on the old ledger
to finish publication. Confirm that `q_a` old witnesses hold the statement. A reader may report
`RETIRED` on less evidence. On the old host, with the opening in place and
before taking in a closing, check `status` too. If it says the end of the
incident halt cannot be told, keep the successor idle. If quorum cannot be
restored, take the decision to the stakeholder.

Retirement keeps the historical views and ends admission on the old ledger.
For an incident, sign the closing before taking any action to purge the history.

## Limits

- SSDS can recover from a process crash. A power cut can lose a reported
  write. Use Git 2.36 or later for real Git witnesses. Earlier Git lacks
  reference syncing and may still accept the commands.
- Disk exhaustion may be reported as a Git failure or too few witnesses
  holding the entry. Check space in the home and on the witness media. If
  the result was unclear, check status before repeating the operation.
- The secret scan can mistake an ordinary long or random-looking folder
  name for a credential. Check the input for secrets first. For a harmless
  path at setup, use a short, plain name.
- SSDS cannot spot a home copied to another computer at the same path, or
  two witness paths later mounted from one store. A recreated store at the
  same path looks empty. Use one writing home and check the mounts yourself.
  If a file witness is missing, remount the original medium before retrying.
