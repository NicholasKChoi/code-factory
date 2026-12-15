# ENG-237 spec-gate report 4

Read at origin/main (dependencies ENG-234, ENG-236, M5 tickets and ENG-233 are not integrated; Scope tells the implementer to read their edited files at the task's base). Lint: no errors; one review-only warning on criterion 4, which is doc, prompt, and comment text and may stay reviewer-confirmed.

## Notes

- The three gaps in report 2 are closed. The ticket now lists step 0.4's `UNKNOWN` rule and the `rebase.sh` opening sentence. Depends on orders the ticket after ENG-236 and the M5 tickets. The budget rule sets `MANAGE_LIMIT` to the end-state size at the task's base.
- Every quoted site matches origin/main.
  - `scripts/rebase.sh` lines 2, 39, and 223.
  - `commands/manage.md` lines 252, 981, 1182, 1235, 1241, 1297, 1959, 1993, 2094, and 2101.
  - `agents/rebase.md` lines 3, 26, and 31.
  - `docs/guide.md` lines 151 and 299.
  - `README.md` line 49, `commands/init.md` line 184, and `commands/upgrade.md` lines 51 and 63.
  - `scripts/allow.sh` line 12 and `scripts/pass-context.sh` line 15.
  - The `ForkTest` refusal table pins the `milestone` row.
- A search for other standalone-only claims about base-behind rebasing found nothing outside the listed sites. The remaining hits (manage.md lines 1141, 1142, 1432, 1463, and 1488, `docs/guide.md` line 493, and the `pr.sh` comments) concern merge retry, Auto-merge, or PR creation, which ENG-234 owns or which are unrelated.
- High risk: the force-push gate is the row-status and merge-state check in `rebase.sh`. Criteria 1 and 2 name `ForkTest` tests that fail when it breaks, in both directions. Criterion 3 covers the conflict exit. The `(rebase)` rework path for a milestone PR is prompt prose over the same exit 3 and needs no new code.
- Item 17: the ticket adds no exception clause.

## Verdict

verdict: READY
