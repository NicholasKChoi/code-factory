# ENG-184 spec gate (round 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-184-rebase-above-hand-merged-pr.md (risk standard, base origin/main).

Lint: `ticket-lint.py --spec` exits 0 with one warning (review-only criterion 5). It is acceptable, because the criterion covers manage.md and rebase.md prose that no test can run, and the `pr.sh base` script behind it is tested by criteria 1-4.

Checked against origin/main. These match the ticket's claims:
- `pr.sh` has no `base` subcommand. Its header, `usage()` and `footer` call have the shape the ticket describes.
- `agents/rebase.md` Bookkeeping 1 holds the inline `gh api ... -f base=<parent>`. It is the only `base=` command in agents, commands, references and docs.
- `manage.md` Rebases has no reconcile caller. Step 0.2 reads `number,state,isDraft,mergedAt,headRefName,mergeStateStatus`, with no `baseRefName`.
- The `rebase.sh` header calls `--merged` the Auto-merge path, and the stack check accepts `<parent>` or `<merged>` as the lowest child's base.
- The open-PR pass step 4 "No Rebases step follows" sits at manage.md line 1210. The ticket covers it.
- `docs/guide.md` line 150 holds the `PR` row.
- No test reads `manage.md`, `rebase.md` or `guide.md` text, and no `test_pr.py` case pins usage text. The Scope line about usage-pinning tests is conditional, so it is harmless.
- No other statement says Auto-merge is the only merge that triggers a rebase of the PRs above it.

## Notes
- Scope tells the implementer to update the `test_pr.py` cases that pin usage text or the subcommand list. A search found none, so the implementer should report "none edited" instead of hunting.

## Spec gaps
- Acceptance criteria 6 vs Scope reconcile caller - the criterion's worked input is "the middle PR of a three-PR stack merged by hand, top PR still based on the merged branch". It expects row `integrated`, a retarget to `baseBranch` and `rebase.sh --merged` with `<parent>` = `baseBranch`. A middle PR sits on the bottom PR's branch, so its base is not `baseBranch` unless the bottom already merged. Scope then sends it to Needs you with no call. The two statements contradict each other, so an implementer cannot tell which behaviour is wanted. Fix: make the example one where the merged PR's base is `baseBranch`, for example "the bottom PR of a three-PR stack merged by hand into `baseBranch`, the next PR still based on the merged branch". Or decide what a merge of a non-bottom PR does, and state it in Scope and in the "base not `baseBranch`" case.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
