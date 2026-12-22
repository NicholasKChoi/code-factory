# ENG-270 spec gate (round 4)

I read the code at `origin/main`. No Depends-on branch is unintegrated. I made no scratch checkout. `ticket-lint --graph` reports no errors, only `sibling-overlap` warnings with ENG-269, 271 and others.

## Checked and fine
- **Round 2 gap closed.** Re-spec 1 dropped the `drive-end.py` `NOT_RUN` edit. `NOT_RUN` at base already matches `next\.(?:sh|py)`. Criterion 4 now only keeps the existing rows passing.
- **Grounded scope.** A search of `origin/main` for `next.sh` and `design-ahead.sh`, with `migrations/` excluded, finds exactly the ticket's site list. That covers `agents/tech-lead.md`, `commands/manage.md`, `commands/upgrade.md`, `pipelines/milestone.md`, `references/manage/*.md`, the `.py` docstrings, `drive-loop.sh`, `merge-message.sh`, `pr.sh`, `stale-body.sh` and the listed tests. It finds nothing in `docs/`, `README.md`, `templates/`, `bot/` or `hooks/`.
- **Other readers of the drive-loop log lines.** I found none beyond `drive-end.py`. The `skipped next.sh pick` and `despite next.sh pick` lines are written only in `drive-loop.sh` (lines 863 and 868).
- **Tests.** The wrapper-naming tests are all covered by Scope item 3's tests bullet or item 4. The listed `.sh`-form fixture lines are allowed where the reader accepts both forms.
- **Criteria.** Each is observable: a test, the lint, or review-checked prompt text. The one review-checked criterion, 7, is on prompt text, which is allowed. No stale counts or quoted function names.
- **Risk, invariants, contracts, open questions, rule exceptions.** `standard` is right: no `criticalPaths` entry applies. There are no open questions and the ticket adds no exception clause. `On merge: none` is valid.

## Notes
- ENG-278 (stale-body port) does not depend on ENG-270, yet ENG-270 edits message text in `stale-body.sh`. Whichever lands second must carry the `next.py` wording.
- ENG-269, 271 and 307 share hub files with this ticket. The rebase agent resolves those conflicts.
- `origin.commit` is the PR base, so the implementer records the merge-base SHA when the PR opens.

## Verdict
verdict: READY
