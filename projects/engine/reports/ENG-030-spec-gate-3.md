# ENG-030 spec-gate 3

Verdict: READY

Read at origin/main (13e2b90): commands/manage.md (Backlog intake, Run log, `next`, `run` step 0, `drive`, `retro`, `discover`), pipelines/discovery.md, pipelines/milestone.md, pipelines/standalone.md, pipelines/docs.md, docs/guide.md, README.md.

Gaps 1 to 4 of gate 2 are closed:
- `run` does intake after reconcile whether picked or named.
- `discover` does intake at discovery.md step 4, and that one intake also covers older untagged items.
- A terminal drive pick that holds the drive lock does intake and logs a count line; a no-lock stop does neither.
- Named-mode behavior lives in Backlog intake, so the hunk limit in criterion 8 holds.

Every statement the ticket says is untrue at the base exists as described:
- Backlog intake's Triage paragraph ("a drive pass leaves them", "stage 0 asks them").
- `run` step 0's restating paragraph.
- discovery.md step 4.
- milestone.md's `0 criteria` table row, stage 0, and stage `1b`.

docs/guide.md, README.md, standalone.md, and docs.md have no untrue statement; their "get triage" lines stay correct.

## Gaps

None blocking.

## Notes (non-blocking)

- A `next`-picked `milestone`, `debug`, or `retro` in an interactive session keeps no run log (only `run`, `drive`, and `babysit` do), so no count line is written there. Criterion 4's "and keeps a run log" covers this; the implementer may state it in one clause.
- A drive's `no milestone` terminal and `next`'s "no active milestone" stop both take no lock. Scope says intake and the count line are skipped for them. Consistent.
- Stage `0 criteria` when it starts a milestone after intake already ran in the same pass: criterion 6 covers it (no second question, one owner wait).
- Risk standard, On merge none, Unverified assumptions none, no Depends-on, diagram present: all fine. No test reads the triage prose.
