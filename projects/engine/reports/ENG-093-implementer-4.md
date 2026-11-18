# ENG-093 implementer report 4

- Branch: eng-093-proof-check-skipped-on-stopped-batch, tip 268db73d4936bcf1c23d670278992a1a5b15c96d
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-093-proof-check-skipped-on-stopped-batch

## Files
- commands/manage.md: new paragraph after the Proof check Exit list (Batch gate step 2). Exit lines and call lines are untouched.
- CHANGELOG.md: one Unreleased bullet.

## Tests
- Prose only, no new tests. `python3 -m unittest discover -s tests/acceptance -p test_manage_next_calls.py`: 6 passed (pins the call and Exit lines).
- I started the full acceptance suite by mistake. It passed 120 s and moved to the background. I could not stop it (no TaskStop tool) and did not use its result. It may still be running and will time out by itself.
- Lint and unit: not run (prose-only change).

## Doc claims
- "A batch already stopped by a failed simplify `git rebase --onto` or `checkout.sh fetch` ... runs no proof check and no relaunch: stop wins over the `relaunch` the script would return ... every batch task stays `tested`, nothing is pushed, and the cause goes under Needs you." This matches the stop wording in manage.md step 2 above it. It covers the first run and the relaunch, as the existing "stops the batch as above" line does.
- The paragraph says "Record the tips as above", which refers to the Proof check intro.

## Invariants
Rules agree across agents: Exit 3/4 lines and the relaunch wording are unchanged and consistent with the new paragraph.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

Status: needs_review
