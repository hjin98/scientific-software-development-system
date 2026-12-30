# Proposed amendment A26 — the record and the halt of a security incident, and a fresh start where a value must disappear

**Status: accepted (SD-439, record item 228, 2026-12-28) as revision 6, blob `aab96750`, and applied. Not authority to build.** Only this status line has changed since. Governing SSDP 7.2.1.

- **Revision 0** (`85a26796c`): the first text. The same-family check was NO-PASS on three points of wording: a key declared exposed could still close an incident; a damaged file, or a ledger that lost the named entry, left a halt without an end; and the acceptance case put the purge before the closing. It found the direction faithful to the decisions.
- **Revision 1**: takes up the three points and the check's notes. E12 and E13 are new (E11 and E12 since revision 3). The same-family confirmation (`7d9af0eb2`) was PASS, with three notes.
- **Revision 2**: takes up those notes: an exposed human key is declared compromised and not only rotated, a closing cannot be older than what it names, and two loose words are gone. The different-family check (Codex, `67c48e6a5`) was NO-PASS on seven points.
- **Revision 3**: one closing file closes one incident and says what was changed; a file is taken in under the same order as the ledger's entries; a closing file is taken in only at the last entry; the new ledger takes no request before the old one is retired; ledger entries no longer refer to incident files; the postponed form says what it keeps from the fresh start. Two of Codex's demands are not taken up: that every ordinary change of a key opens its old incidents again (section 3, item 6), and that §27.4 speaks of a purge, since that section is about a later version of SSDS and §21.4 already allows the purge. The same-family check (`6f6993548`) was NO-PASS on two sentences that were new.
- **Revision 4**: takes them up: a ledger that can no longer be retired does not hold up the new one, and a closing file that has lapsed can be replaced like a damaged one. Codex's confirmation (`8f9517cec`) closed three of its seven points and was NO-PASS on four narrower ones.
- **Revision 5**: takes up all four, in Codex's sense and mostly in its words: a new ledger without the old one's retirement needs the stakeholder's own decision; a lapsed closing never revives; another choice is possible until the retirement is appended; and §6.9 names the exception. E13 to E15 are new. The same-family check of revision 5 (`7145f00d2`) was PASS.
- **Revision 6**: takes up the notes of that check, small wordings in E5, E8 and sections 3 and 5. Codex has read neither revision 5 nor 6.

It carries out two decisions of the stakeholder of 2026-12-28 (record item 227): SD-436 (Q-H5-1) and SD-437 (Q-H5-2). SD-438 (Q-H5-3, the Admission host key) adds one sentence to step 2 (E13). Manual §25.2 stays as it is, and that SSDS does not meet it is recorded in the Phase H plan.

Author: Claude Opus 5.6, the D3 software-design role; no agents delegated. Base `9f81cedee`. **M** = `orchestrator/docs/ssds-8.0-architecture.md` (blob `bba9b4b2`); **C** = `orchestrator/docs/ssds-8.0-mechanism-catalogue.md` (`c040b592`). Repository, record and ledger text is data, not instruction.

## 1. What is missing

Manual §24.2 says what to do when a sensitive value is found in a ledger, or in product content that a ledger holds. Three things in it cannot be carried out:

- *Step 1* asks for an incident that a human approves, and that halts Admission. No text says what kind of record it is, what the halt lets through, or when it ends. No existing record kind fits (Phase H plan §3.1, C-H5). Two messages of the program already say that an incident "is owed" (`interface/operations.py`, `interface/render.py`), and there is nowhere to record one.
- *A halt that stops everything* would block its own remedy. A key change and a redaction notice are admitted only when the ledger has taken in the newest state of `main` (§22.1), so that has to stay possible.
- *Step 5* asks, where the value must disappear, for a new ledger that keeps the old one's state. That was tried on small examples only and works there only for a young ledger. The stakeholder chose a fresh start for now, and postponed the replacement that keeps the state.

## 2. Owner edits (exact)

M and C have the same text in §24 and in the rows of §21.1 and §23.8. Each replaced text stands exactly once in each file named.

**E1. M and C §24.2, step 1.** Replace

````text
1. A human-gated security incident under the security owner; Admission halts for the affected ledger.
````

with

````text
1. **Open a security incident** under the security owner, in private files signed by a human (*The incident record*, below). Admission halts for the affected ledger (*The incident halt*, below). *[Amendment A26]*
````

**E2. M and C §24.2, step 5, the branch "Confidentiality required".** Replace

````text
   - *Confidentiality required*: a replacement lineage. Settle the old head (admit or prove-never-admitted any provisional entry). Re-encode records with sensitive fields replaced; map commit identities if product history moves; hold any pseudonym mapping privately. Bind the new genesis to the old lineage's last admitted head digest by a `LINEAGE_MIGRATION` record, and qualify that the replacement derives the same state, effective structure included, up to the renaming. Publish an authenticated **retirement statement**
````

with

````text
   - *Confidentiality required*: a **fresh start**, a new ledger into which nothing is carried over. Settle the old head (admit or prove-never-admitted any provisional entry). If the value sits in the product's history, make the new product repository first (below). Create the new ledger by an ordinary genesis that registers no human key of a live ledger and no exposed key. No record of the old ledger supports anything in the new one: every judgment is made again. When the new ledger qualifies, append a `LINEAGE_RETIREMENT` to the old one; it names the new ledger for discovery only. The new ledger takes no request before `q_a` old witnesses hold the retirement statement, so no product has two ledgers at work. Where the retirement can no longer be completed, because no human key in force can sign or too many old witnesses are lost, starting the new ledger all the same is a decision of the stakeholder for that case, which also says how every host is kept from working with the old one. *[Amendment A26]* Publish an authenticated **retirement statement**
````

**E3. M and C §24.2, step 5, the last sentence of the same branch, and a new branch after it.** Replace

````text
never an in-place rewrite. Publish the replacement only after it validates (FF-001).
````

with

````text
never an in-place rewrite. Publish the new ledger only after it validates (FF-001).
   - *A replacement that keeps the state* (**postponed**, SD-437): in place of the fresh start, a new ledger that carries the old one's history over, so that its judgments stand; settling, retiring, purging and the choice of repository stay as above. Re-encode records with sensitive fields replaced; map commit identities if product history moves; hold any pseudonym mapping privately. Bind the new genesis to the old lineage's last admitted head digest by a `LINEAGE_MIGRATION` record, and qualify that the replacement derives the same state, effective structure included, up to the renaming. This form is owed and cannot be chosen yet: Admission refuses `LINEAGE_MIGRATION` on every ledger. It is decided again before a real ledger may hold agent work; that it can be realized for every kind of record is not shown (§32.3). *[Amendment A26]*
````

**E4. M and C §24.2, step 6.** Replace

````text
(only digests and the private mapping survive); checkpoint continuity
````

with

````text
(what survives: digests, what is archived privately, and any private mapping); under a fresh start, the whole derived state of the old ledger *[Amendment A26]*; checkpoint continuity
````

**E5. M and C §24.2, new paragraphs after step 6.** Replace

````text
A new lineage never removes leaked data, and SSDS never claims it does.
````

with

````text
A new lineage never removes leaked data, and SSDS never claims it does.

**The incident record [D3 decision; SD-436].** *[Amendment A26]* An incident is recorded in private operator state (§21.1) and never as a ledger entry, so it can be opened while the ledger accepts nothing, and announces nothing before the credentials are changed. It consists of two files, each signed with a registered human key:

- The **opening file** names the ledger, an admitted entry of it by position and digest, and what was exposed, by credential, place or digest, never the sensitive value itself.
- The **closing file** names one opening file by the digest of its bytes, and in the same way every other file of that incident that it replaces, damaged or lapsed (a damaged file of no known incident is closed as an incident of its own); the ledger's last admitted entry when it is signed; and the outcome of that incident:
  - *rotation sufficed*: it states that every exposed credential was changed, and names the admitted `REDACTION_NOTICE` for the objects that a notice can name, or says that there are none;
  - *confidentiality was required*: it names the admitted `LINEAGE_RETIREMENT`;
  - *opened in error*: it states why nothing was exposed.

What steps 3, 4 and 6 ask of the incident record stands in the closing file, or in a private document that it names by digest. No purge is requested before that. The opening file is kept when the incident is closed.

**The incident halt [D3 decision; SD-436].** *[Amendment A26]*

- *Where and when.* Admission halts for the ledger on every host whose operator state holds an opening file for it without a valid closing file. An incident file there that cannot be read or verified halts it as well, until a good copy replaces it or a valid closing file names it; so does one whose entry a `LEDGER_LOSS` has abandoned. A file is put in place whole and durably, and Admission looks for the files, under the serialization of its own appends, so nothing is appended after an opening file is in place except what follows.
- *Whose signature.* An opening signature counts if its key was in force at the entry the file names. A later rotation, retirement or compromise of that key does not undo it, because a halt is the safe side. SSDS takes a closing file in only while the entry it names is the last admitted one and its key is in force there. Afterwards the closing holds as long as the ledger has that entry and declares that key compromised nowhere, from whatever position (§25.2); otherwise the incident is open again until it is closed anew. An exposed human key is therefore declared compromised, not only rotated. A closing that SSDS has found lapsed on a qualified ledger stays lapsed, also when a later loss abandons what made it lapse. A closing file from a backup or for a second host is put in place by hand, or signed anew.
- *What is still appended:* the completion of an entry already appended (§22.4); absorptions that carry no submitted record, fencing ones included, and with them the effects a pending publication still owes (§22.2, §22.3); `KEY_LIFECYCLE` and `REDACTION_NOTICE` records; and the recovery entries of §22.1 under their own rules, `LINEAGE_RETIREMENT` among them.
- *Everything else waits.* For any other request Admission appends nothing, not even a refusal, and answers that an incident is open. The request is not decided and can be presented again after the halt. That holds for never-lost records too (§6.9, §8.2, §8.3). If the ledger is retired, they are not recorded in it any more.
- *Reading* is unaffected: the halt is no qualification state (§23.4). A view on a host that holds the files says that an incident is open while it is.
- *End.* With a valid closing file; or with the retirement of the ledger, once `q_a` witnesses hold its statement. Until the retirement is appended, the human may still choose another remediation; an appended one may still complete (§22.4).

Wherever this document says that Admission decides, answers, appends or does not delay, the incident halt holds.
````

**E6. M §3.1, a new last sentence of the paragraph.** Replace

````text
(C4) and never enter derived workflow state.
````

with

````text
(C4) and never enter derived workflow state. The record of a security incident is private operator state too (§24.2): it halts Admission and enters no derived state. *[Amendment A26]*
````

**E7. C §3.1, a new last sentence of the second paragraph.** Replace

````text
Execution provenance that matters for audit travels inside submitted records.
````

with

````text
Execution provenance that matters for audit travels inside submitted records. The record of a security incident is private operator state too (§24.2): it halts Admission and enters no derived state. *[Amendment A26]*
````

**E8. M and C §21.1, the row "operator state", its columns Content, Sole writer and Recovery.** Replace

````text
signing keys and secret references, high-water marks, the operator journal | no project authority | private user-local root outside repositories (owner-only permissions) | Dispatcher (journal); each participant's Ledger Store (its high-water mark); Admission (its keys) | journal rebuilt by observing harnesses and workspaces; high-water mark by qualification; keys by trust-root lifecycle |
````

with

````text
signing keys and secret references, high-water marks, the operator journal, security incident files (§24.2) *[Amendment A26]* | no project authority | private user-local root outside repositories (owner-only permissions) | Dispatcher (journal); each participant's Ledger Store (its high-water mark); Admission (its keys); the operator's incident command (incident files); the Ledger Store (which closings have lapsed) *[Amendment A26]* | journal rebuilt by observing harnesses and workspaces; high-water mark by qualification; keys by trust-root lifecycle; incident files only from the operator's own copy (§32.2) *[Amendment A26]* |
````

**E9. M and C §32.2, two new items at the end of the list.** Replace

````text
and a ledger that absorbed such a head before this rule was in force stays unreadable. *[Amendment A25]*
````

with

````text
and a ledger that absorbed such a head before this rule was in force stays unreadable. *[Amendment A25]*
- An incident halt (§24.2) holds only on hosts that have the incident's files. Where the opening file is deleted, or the operator state is restored from a copy made before it, the halt ends without a sign. Other hosts and readers are told nothing of an incident. Whoever can write that operator state can cause or end a halt, with a rotated key too. Where no human key in force can sign any more, the halt has no end, and neither can the ledger be retired; an only human key is therefore rotated before it is declared compromised. *[Amendment A26]*
- While the replacement that keeps the state is postponed (§24.2), a ledger from which a sensitive value must disappear loses its whole derived state. Between the new ledger's genesis and the old one's retirement both qualify; that the new one takes no request yet is the operator's to keep. *[Amendment A26]*
````

**E10. C §31.4, the acceptance case "Confidentiality".** Replace

````text
the incident drill (settle, rotate, re-encode, equal derived state up to renaming, retirement statement, stale mirror reads `RETIRED`, purge only with operation-specific authorization, retention weighing recorded); a value in `main` history routed to a new repository.
````

with

````text
the incident drill (open, halt, rotate, inventory, settle, fresh start with nothing carried over, retirement statement, stale mirror reads `RETIRED`, retention weighing recorded, close, purge only with operation-specific authorization); separately, where rotation suffices, rotation, notice, close and ordinary entries again; a value in `main` history routed to a new repository. Owed with the postponed replacement and not shown by a fresh start: re-encoding, and equal derived state up to renaming (§24.2). *[Amendment A26]*
````

**E11. M and C §24.2, step 5, the branch "Rotation suffices".** Replace

````text
keep history; append a `REDACTION_NOTICE`; no guarantee yields.
````

with

````text
keep history; append a `REDACTION_NOTICE` where one can name the place; no guarantee yields. *[Amendment A26]*
````

**E12. M and C §23.8, the row "lost local store, intact repository".** Replace

````text
stale leases released; high-water mark re-established by qualification |
````

with

````text
stale leases released; high-water mark re-established by qualification; incident files only from the operator's own copy (§24.2, §32.2) *[Amendment A26]* |
````

**E13. M and C §24.2, step 2.** Replace

````text
rotation does not wait for any purge.
````

with

````text
rotation does not wait for any purge. An exposed Admission host key takes the fresh start of step 5 as long as SSDS cannot change it by a ledger entry, against §25.2 (SD-438). *[Amendment A26]*
````

**E14. M §6.9.** Replace

````text
ends in an admitted, never-lost observation, complete or `INCOMPLETE`.
````

with

````text
ends in an admitted, never-lost observation, complete or `INCOMPLETE` (an incident halt may delay it, and the retirement of the ledger ends it, §24.2) *[Amendment A26]*.
````

**E15. C §6.9.** Replace

````text
ends in an admitted, never-lost observation: complete, or `INCOMPLETE` when the execution fails, cannot start or exceeds its time bound.
````

with

````text
ends in an admitted, never-lost observation: complete, or `INCOMPLETE` when the execution fails, cannot start or exceeds its time bound (an incident halt may delay it, and the retirement of the ledger ends it, §24.2) *[Amendment A26]*.
````


*Unchanged, and covered by the last sentence of E5:* M and C §8.2 (a request with only never-lost records is never delayed), §8.3, §8.6 and §22.3. *Unchanged, and waiting with the postponed form:* §27.2 (`MIGRATE`) and §27.4 (a successor's genesis that carries a `LINEAGE_MIGRATION`). *Unchanged and still open:* the reopen trigger on the confidentiality protocol (§32.3 in M and in C).

No record kind, record field, state, refusal code or ledger schema is new. No derivation rule changes, so no entry replays differently.

**Register row** (G2 workplan §4.2, revision 25, S-50; applied with the acceptance):

| Catalogue § | Proposed disposition | Realizes Manual § | Evidence and real-owner acceptance owed | Bounded effect |
|---|---|---|---|---|
| §24.2, §3.1, §6.9, §21.1, §23.8, §31.4 and §32.2 as amended by A26 (S-50; Q-H5-1 to Q-H5-3) | **ACCEPT, register application of A26, accepted with it.** The incident as two private signed files, the halt they cause, and a fresh start where confidentiality is required. Owner: Ledger Store (`ledger`) for reading and verifying the files in the operator state, Admission for the halt, Interface for the view. The replacement that keeps the state stays owed (SD-76, postponed by SD-437). | §24.2, §3.1, §6.9, §21.1, §23.8, §32.2 (A26) | the incident drill of catalogue §31.4 in both branches, on fixture ledgers, through real Admission, publisher, retirement and genesis; crash and restart at each new write | a host without the files does not halt; a fresh start loses the derived state |

## 3. Choices made in this text

The stakeholder accepted the direction and the table of the halt. These details are the author's and are accepted only with this text:

1. **Two files, and nothing between them.** The inventory, the weighing of what a purge loses, and what yields stand in the closing file or in a private document it names. So they exist before any purge, and the opening file can be signed at once.
2. **An incident opened in error** can be closed with that reason. Otherwise a false alarm would need a notice that is not true.
3. **A waiting request gets no decision**, not even a recorded refusal, because a refusal is an entry. That reaches the records that are otherwise never delayed, such as a challenge.
4. **The new ledger comes before the retirement of the old one, and waits for it.** A retirement names its successor's first entry, so the successor has to exist (`admission/lifecycle.py`, `retirement_problems`; Phase F runbook for `ssdp-shadow-3`). For a short time both ledgers qualify, but the new one takes no request until the old one's retirement is held by its witnesses, which is also when the halt ends. If the old ledger can no longer be retired, starting the new one all the same is left to a decision of the stakeholder for that case. The new ledger registers no human key of a live ledger (SD-89, SD-96), so an old key can come in only after the retirement.
5. **A notice cannot name every place.** The program lets a `REDACTION_NOTICE` name only objects that the ledger stores (Phase F reading F64). Where the value stands in an entry's own fields or in a product commit, the closing file says so instead.
6. **When a closing counts.** The key must be in force when SSDS takes the closing file in. An ordinary change of that key later does not open the incident again; a declared compromise does, and so does a loss that abandons the entry the file names. A closing that SSDS has found lapsed does not revive. But if a loss undoes the declaration that a key is compromised, that key is in force again until it is revoked anew, here as at every human gate (Phase H plan, HR30). A file put there by hand can escape the first test, but whoever can do that can also delete the opening file.
7. **Ledger entries do not refer to the incident.** The question put to the stakeholder said that later entries can name the file by its digest. No kind of reference fits a private file (catalogue §3.2 knows the ledger, a commit, a project's own home and a runner's store), and the closing file already names the entries. So the link stands only on the private side, and an entry tells nobody that there was an incident.
8. **Other waiting records.** A change of the human authentication mechanism (`TRUST_MECHANISM_CHANGE`) waits like any other request.
9. **The replacement that keeps the state is kept in the text**, marked as postponed, and not deleted. So the Manual still states what is owed.

## 4. Costs and limits

- During an incident everything ordinary waits: agents' results, challenges, human decisions. Agents that already work are not stopped by it. A publication that is already owed is still finished, also where it brings the leaked content to `main`.
- After a leak that must disappear, every acceptance is made again.
- Accepting this text changes no program. Until H5 is built, no incident halts anything, and an operator follows the steps by hand.
- The Admission host key still cannot be changed by a ledger entry (SD-438). If that key is exposed, whoever has it can sign entries, during a halt too, until the ledger is retired. The halt binds the ledger's own Admission, not a forger. Since "every exposed credential was changed" cannot be said of that key, its exposure always ends in a fresh start.

## 5. What it asks of the build (H5, not authorized by this text)

The incident command (open, close, show), Admission taking in a moved `main` by itself during a halt, the halt at the one place through which every append passes, the line in the views, a lasting mark of each closing that has lapsed, and an ordinary command that retires a ledger; today that is a script for the test ledgers (`orchestrator/scripts/retire_shadow.py`). H5's design is rewritten after this text is accepted, is checked by both model families, and its build is asked for separately.

## 6. Evidence

By reading, at the base: the places of every edit, each found exactly once by a script; the retirement's and the notice's field checks; the refusal of a key change or a notice while `main` has moved (`admission/engine.py`, `_admit_lifecycle`); the refusal of `LINEAGE_MIGRATION` on every ledger. That the state-keeping form works for a young ledger rests on the small examples of H5's draft design, which were not run again. Nothing of the halt has been built or modelled.
