# ENG-249 implementer report 9 (Rework 2)

- Ticket ENG-249, branch eng-249-manage-drive-next-checkouts-pointers, tip 2ffa407b4f9a45beab06af6c49f0aab39ab354ba, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-249-manage-drive-next-checkouts-pointers.
- Base SHA 2489f11: `commands/manage.md` 178,617 B before; 170,616 B after (62 more than the 8,000 B floor of 170,617: 1 B margin; 8,001 B smaller).
- `checkout.sh task` reused the checkout; tip unchanged (67e8e89) so no own-commit check applied.

## Files touched
- `commands/manage.md`: two edits.
- Ticket Rework 2 box ticked.

## Fixes
1. Design handoff sentence restored to base wording: "an interactive session in the code repo as where to run it (reachable from a phone through Remote Control, docs/guide.md), and the milestone's design conversation, whose polls are answered in that session, as what waits on it".
2. New cut in Checkouts (about 90 B): "No step removes `.claude/worktrees` entries or runs `git worktree prune`." Held by the `checkout.sh` header: "clean never prunes or writes the code repo", with the `git worktree prune` command named only as the line printed for a normal shell. No other file under agents/, pipelines/, references/, docs/, README.md cites the sentence (grep for `worktree prune` found only manage.md and the script).

## Tests
- `test_load_budget.py`: 4 tests OK. `test_allow_coverage.py`: 19 tests OK. No test, script, or other file changed. Prose-only, so no mutation items exist (`mutation-items.sh` lists no test changes) and no codegen, build, or lint applies.

## Mutation checks
None: the diff adds or changes no test, row, or assertion.

## Invariant check
Handoffs wording and every Scope-kept rule are unchanged; no behavior change.

## Verdict
verdict: needs_review
tip: 2ffa407b4f9a45beab06af6c49f0aab39ab354ba
