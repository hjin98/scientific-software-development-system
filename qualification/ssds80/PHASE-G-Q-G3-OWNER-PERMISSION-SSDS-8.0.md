Governing SSDP version: 7.2.1.

# Phase G Q-G3: the owner's permission for the `mdstats` rehearsal (step 11)

Status: given by the stakeholder, who owns `mdstats` (SD-331), on 2026-12-17. This file holds the permission
SD-331 requires before the copy is opened, for Q-G3 items (i) to (v) and Q-G20's needs (SD-334).

**How it was given.** Claude Opus 5.5 drafted the text at the stakeholder's request ("Also draft the permission
text"). It recommended a choice for each open item, and the stakeholder said "Yes, fill in the draft with those
choices". Claude filled them in and asked "Do you adopt the permission text as written?" The stakeholder answered
"Adopt as written". Claude then pointed out that the text named the rehearsal folder's local path, which its own
item (iii) keeps out of this public repository. It asked whether to record the text with placeholders or allow that
one path, and the stakeholder answered "Use placeholders".

**What is verbatim.** The text below is the adopted text word for word, with two exceptions:
- *Placeholders.* Three local paths are written as placeholders:
  - `<rehearsal folder>` for the folder;
  - `<copy>` for the bare copy inside it;
  - `<work>` for the work directory inside it.

  The adopted text with the real paths, the draft as adopted and signed, is kept in `<work>`, outside this
  repository (item (iv)); its SHA-256 is `8547fa389c7fa9b69900fdc5a605c0230715c9b3b5942adcaf9e96c6a2bcac3b`.
- *Notes left out.* The draft's explanatory notes, which it said are not part of the permission, are omitted.
- *Signature.* The stakeholder signed the draft's closing line themselves, in place of its placeholder; it is kept
  as written.

**Timing.** The copy was made before this record, at the stakeholder's instruction of the same day ("Can you setup
the working directory and clone a copy yourself?"; Phase G plan §9, revision 82). Item (i) records that. Nothing has
opened the copy since.

---

I am the owner of `mdstats`. For SSDS 8.0's step 11 rehearsal, I give the following permission.

**(i) The copy and what may be made from it.**
A bare mirror copy of my local `mdstats` repository was made at my request on 2026-12-17, at
`<copy>`. My original repository is never written. The copy is read only, and
SSDS never writes it. Claude's operator tools may read the copy, in windows I authorize one at a time. From the copy
they may build a separate pilot repository, in which each commit of one first-parent line, from a baseline I choose
onward, is re-created with an added `.ssds/` folder, together with a map file pairing pilot and original commits.
I read the G2 requirement "read-only clone" as: the copy stays read-only, and SSDS writes no repository it observes.

**(ii) The pilot ledger.**
A pilot SSDS ledger in a dedicated SSDS home under `<rehearsal folder>` may hold copies of the pilot
repository's objects, and so copies of `mdstats` file contents. It is kept on this machine only, and is never pushed
or uploaded.

**(iii) What may be published.**
This project's repository is public on GitHub and pushed weekly. Its committed records may contain:
- commit identities and paths inside the repository: yes (already given);
- local filesystem paths (for example `<rehearsal folder>`): no;
- counts (commits, files, objects, regions) and sizes in bytes: yes;
- wall times of the tools' steps: yes;
- branch and tag names: no;
- file-type classifications (for example how many Python files, notebooks, data files): yes;
- content excerpts (code, commit messages, author names): no.

Anything not allowed here stays in `<work>` and is never committed.

**(iv) Retention and deletion.**
The copy, the `clone_boundary` snapshots, the survey reports, the `.ssds` drafts, the pilot repository and map, and
the pilot SSDS home are all kept under `<rehearsal folder>` until the G2 gate review closes. Then
Claude deletes them when I tell it to. Nothing from them is copied elsewhere,
except what item (iii) allows into this project's records.

**(v) Findings.**
Findings about `mdstats` (for example history that SSDS refuses, or defects the rehearsal reveals) are reported to
me in the session and recorded in this project's plan, within item (iii). Claude makes no
change to `mdstats` itself and opens no issue or pull request on it.

**Windows.** Each window that opens the copy, the pilot repository or the pilot ledger still needs my
authorization at the time. That starts with the first, read-only survey (11d-ii).

HJ, 12/17/2026
