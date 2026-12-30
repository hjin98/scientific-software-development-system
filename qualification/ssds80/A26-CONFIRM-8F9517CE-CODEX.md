# NO-PASS

A26 revision 4, SSDP 7.2.1, commit `8f9517cec1e679ad713dedb9c0ca0ff7820e9523`, proposal blob `44d088b27`. Reviewed against record item 227, Phase H §7, C-RET and HR30, and the pinned Manual and catalogue.

## The seven points

1. **Open.** Ordinary rotation can leave a valid close in force. Loss can revive a close already invalidated by a known compromise.
2. **Closed.** One opening digest per close, incident-specific dispositions, notices for nameable objects, and a reason for a finding of no exposure.
3. **Closed.** Durable whole-file installation and the final append check share local serialization. An opening remains after closure.
4. **Open.** The temporary refusal and remediation route are clear. §6.9 still promises eventual admission for an observation owed when the ledger retires.
5. **Open.** Revision 4 permits unretired cutover. A pending publication or provisional retirement also changes what can safely be promised.
6. **Closed.** E3 preserves authenticated migration and equal-state qualification. §27.4 governs system-version succession, and §21.4 already permits the confidentiality purge.
7. **Closed.** Private files carry the links. The accepted stop and existing reference schema require no ledger-side link.

## Blockers and replacement text

**E2, E9 and §3 item 4.** SD-437 requires retirement. Loss of the only human signing key can leave ordinary Admission running on another host without the incident files. Revision 4 lets both ledgers serve the same repository and still commands publication of the unavailable statement. Replace the abandonment exception and make the cutover condition explicit.

> Settle the old head and its pending publications under §§22.2–22.4. Qualify the successor under §19.9 and keep it inactive until the retirement statement is held by `q_a` witnesses of the set in force at retirement. If retirement cannot complete, activation is unsupported under this procedure. Any exception requires a stakeholder decision and exclusion of overlapping authority, including on hosts without incident files.

In §24.2 step 2, add the SD-438 exception to the immediate rotation requirement.

> An exposed Admission host key requires the fresh-start branch while the §25.2 key-change nonconformance remains open.

**E5, “Whose signature,” and §3 item 6.** A close at a retained entry lapses when a later admitted declaration marks its signer compromised. Losing that declaration can revive the same close, contradicting “until it is closed anew.” Add:

> A known admitted compromise declaration disqualifies that key for incident closure even if a later loss abandons the declaration. A close invalidated this way stays invalid until the incident is closed anew by an eligible signer.

**E5, “End.”** An admitted retirement entry can precede quorum publication, and C-RET can block recovery on a provisional retirement. Replace the retirement timing and last sentence.

> On the retirement path the halt ends only when the retirement statement reaches its required quorum. Choose another remediation before the retirement is appended. Once appended, a provisional retirement may still complete under §22.4 and C-RET.

**§6.9, Manual and catalogue.** Qualify the observation guarantee where it is stated.

> The incident halt (§24.2) may delay admission of the observation. Retirement ends admission of that observation on this ledger.

## Notes and unchecked scope

Manual placement of a backup close remains an operator trust boundary. The same writer can delete the opening. H5 should test restart, replacement of damaged and lapsed files, and retirement publication below quorum.

The Git diff and an in-memory application confirmed 21 unique anchors across 12 edits. No other material findings. No agents, runtime tests, live custody checks, or postponed migration qualification. H5 design and implementation are outside this review.
