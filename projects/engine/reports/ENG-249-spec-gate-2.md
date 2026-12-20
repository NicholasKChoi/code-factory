# ENG-249 spec-gate report 2

Ticket: `tickets/ENG-249-manage-drive-next-checkouts-pointers.md` (Chore, standard, M6).

## Checks

- Lint: no errors. Sibling-overlap warnings are on `commands/manage.md` and its shared script names. The sibling tickets edit other manage.md sections, and ENG-258 depends on all of them, so parallel work is fine. The three review-only warnings (criteria 3 to 5) are on prompt prose, which a reviewer may confirm.
- Grounded: all four headings exist at `origin/main`: `## Mode: drive`, `### Fresh-session loop`, `## Mode: next`, `### Checkouts`. So do the Handoffs paragraph, the Retro trigger call, the **Pass driver** paragraph, the scratch-name table and the pick-to-stage table. The headers of `scripts/drive-loop.sh`, `scripts/checkout.sh` and `scripts/next.py` (docstring and `RULES`) hold the restated contracts. The header of `drive-loop.sh` does not state terminal picks, as the ticket says.
- Size: the four sections come to about 26.5 KB. The cut of about 8.6 KB (at least 8,000 B) is plausible.
- Risk: standard is right. `commands/manage.md` is not in `criticalPaths`, and the ticket edits no `scripts/checkout.sh` symbol.
- Invariants: the three named match the `Paths:` of the entries that touch `commands/manage.md`.
- On merge `none`, Unverified assumptions `none`, Open questions `none`: all fine.
- No test depends on the change. The ticket forbids test edits, and `MANAGE_LIMIT` stays as is.
- Rule exceptions (item 17): the ticket adds no exception clause.

## Notes

- The ticket's byte baseline (178,119 B "at base `c04359b`") is stale. `origin/main` is at `2489f11`, and `commands/manage.md` is 178,617 B there. Criterion 1 is relative to the base, so it still works. The implementer should record the byte count of the base they branch from.
- ENG-253 edits `next.py`'s tag regex, not `RULES`. ENG-246 switches `next.py`'s readers to `state.py`. Neither changes the docstring rules this ticket points at.

## Spec gaps

- Context and Scope - they give the byte baseline and "at base `c04359b`", but `origin/main` is `2489f11` and manage.md is 178,617 B; the design-lane commit changed it - an implementer comparing against 178,119 would misjudge the 8,000 B criterion - fix: state the baseline as the byte count of `commands/manage.md` at the base the implementer branches from, and keep the "about 8.6 KB" target relative to it [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
