Governing SSDP version: 7.2.1.

# Phase G Q-G3: draft permission request to an external repository's owner

Status: draft by the author, for the stakeholder (SD-143). The stakeholder chooses the repository, edits the text and
sends it. When the owner replies, the reply is recorded word for word in
`PHASE-G-Q-G3-OWNER-PERMISSION-SSDS-8.0.md` before any access (Phase G plan Q-G3, SD-107, SD-122). Until then step 11
stays blocked and nothing about the repository is cloned, read or contacted.

Placeholders: `<OWNER>`, `<REPOSITORY URL>`, `<COMMIT>` (the commit the clone is fetched at; the default is the
latest release tag), and `<YOUR NAME>`.

---

**Subject:** Permission to run a read-only provenance tool over a local clone of `<REPOSITORY URL>`

Dear `<OWNER>`,

I develop SSDS, an experimental tool that tracks the provenance and review state of changes in scientific software
repositories. Before we use it on our own projects, we want to test it on one real, public scientific code base. I
would like to ask your permission to use `<REPOSITORY URL>` for that test. Everything runs on my own machine: nothing
is ever written to your repository or its remote, and no issue, pull request or message is sent to it.

Specifically, I am asking permission for the following:

1. **A local, read-only clone.** I would make one bare clone on my machine, fetched once at `<COMMIT>`. Submodules,
   LFS content and checkouts are not fetched, and no code from the repository is executed, imported or built. To
   replay your published history, the tool moves one local branch in my own clone through that history, and
   nothing else in the clone changes.
2. **A local record.** The tool keeps its own record of that history in a separate directory on my machine. The
   record contains copies of the repository's Git objects.
3. **What we publish.** Our project's test records, which are public, would contain only commit identifiers, file
   paths, counts and classifications (for example, "this path looks like generated output"). They would contain no
   excerpts of your code or documents, unless you allow it.
4. **Retention.** I would delete the clone and the record when the test ends, by `<DATE>` at the latest. If you
   prefer, I can delete them at your request at any time.
5. **Findings.** If you would like, I can send you a short summary of what the tool reported about the repository's
   history. You can also decline this.

Please reply with yes or no for each item, or with any conditions you would like to add. I will record your reply as
you wrote it before doing anything with the repository. If you would rather not take part, that is completely fine.

Thank you for considering it,

`<YOUR NAME>`

---

**Notes for the stakeholder (not part of the message):**
- A public repository with an active maintainer and a few hundred to a few thousand commits keeps the replay cheap
  (Q-G4 (a)). The Phase G plan prefers one whose history includes generated files or notebooks, because those
  exercise the classifier.
- Item 1's "moves one local branch" is Q-G4 (a)'s replay (SD-108). Item 2's copies of objects is GR5.
- If the owner refuses item 3's identifiers or paths, the step 11 evidence must stay private. Say so in your reply
  and I will adapt the plan.
