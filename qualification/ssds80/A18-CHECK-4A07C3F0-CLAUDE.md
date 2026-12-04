# Claude check of the A18 draft `4a07c3f0`: NO-PASS (two blockers, both simplifications)

Checker: Claude Opus 5.5 (Claude family), coordinator; the draft is Codex Astra's. Governing SSDP 7.2.1. Read: the whole draft, catalogue §§10.2-10.4, 13.5-13.7,
27.3. Ran nothing.

**Sound:** the request as a `FINDING` with a typed retained object; the exact `T`, frame and run; the reader rule (outside known authors and their
lineages, unknown authors disclosed); the request as an ordinary source to examine; S3 derivation that never reads coverage; the acceptance cells.

- **B1. The one-shot lifecycle is unneeded machinery.** It overrides §§10.3, 10.4, 13.7 and 15.2, and needs its own Dispatcher, loss, withdrawal and
  "never returns" rules. The instruction that "nothing may repeat by itself" (the coordinator's wording, not the stakeholder's) meant no
  *coverage-driven* repetition. The ordinary lifecycle already bounds a task: one result per task, at most the iteration budget (3) for an incomplete one, then the principal.
  **Repair:** one request derives one ordinary `INVESTIGATE` obligation that uses the existing lifecycle unchanged. It exists while the named state still holds `T`, as
  every triple-bound obligation does. A later source never reopens it, because nothing reads coverage. Delete every override. Keep a special rule only if you can name the
  ordinary rule that would otherwise fail, with its trajectory.
- **B2. Q3 is settled.** `ssds-rules/4` is the version under development, on signed scratch fixtures only (SD-229, SD-259; detailings 7a, 7b-i, 7b-0). Its semantics have changed in place,
  each with a cache version, throughout this plan. No real ledger holds it. State this in one line; it is not a stakeholder question.

**Notes.** N1: with B1, Q2 shrinks to the reader rule. N2: keep REVALIDATE as accepted §13.5 has it. N3: aim for under 120 lines in all, the Manual
text under 25.
