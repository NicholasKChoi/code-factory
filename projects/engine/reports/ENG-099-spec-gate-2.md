# ENG-099 spec gate (report 2)

**Verdict**: READY

Read at origin/main (commands/manage.md, tests/acceptance/test_merge_message.py, CHANGELOG.md, REPO.md, INVARIANTS.md).

## Checks
- Grounded: Auto-merge exit 0 bullet, preparation-failure bullet, Failed merge paragraph, Decline line `merge-failed` bullet, Open-PR pass step 5 (line ~1011-1015), end-of-Auto-merge paragraph (~1366-1368), Batch gate step 5 (~1231) all exist and say what the ticket quotes. The exit 0 bullet already mentions "a failed or denied `gh pr ready`" only for `clean`.
- Contradicting readers: Open-PR pass step 5 and the end-of-Auto-merge paragraph both say a failed-merge PR "already ran `gh pr ready`"; the ticket names them. Batch gate step 5 ("preparation or merge fails") needs at most a wording touch. No readers in agents/ or init.md contradict.
- Invariants: both named entries cover the touched paths (commands/manage.md). No contradiction; no new gh call path.
- Risk standard: prose only, no criticalPaths entry touched. Fine.
- Unverified assumptions none: acceptable for prose; the "PR stays a draft on failure" is the ticket's stated intended behavior, not a faked dependency.
- No other open ticket overlaps (prose in the same paragraph as ENG-096..098, which are integrated or on their own branches; check the merge order when ENG-098 lands since it edits the same exit 0 bullet).
- Stack effect is decided by "agreeing with the preparation-failure bullet" (PRs above fail `stack`).

## Notes (non-blocking)
- tests/acceptance/test_merge_message.py `PROSE` pins exact phrases in the exit 0 and preparation-failure bullets (e.g. "(a failed or denied `gh pr ready`), run `clean`...", "The PR runs neither `gh pr ready` nor `gh pr merge` this call", "any other exit except a permission denial: a preparation failure"). The new sentence must be added without rewording those phrases; the last acceptance criterion catches this, but the implementer should know up front.
- Optional: add a `PROSE` row for the new `gh pr ready` failure sentence so the rule is pinned like its neighbors. Not required for a standard chore.
- ENG-098 (single-quote body file path) edits the same exit 0 bullet; rebase on it, whichever lands second, to avoid conflict.
