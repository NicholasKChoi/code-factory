# ENG-044 implementer report 1

Status: needs_review
Branch: eng-044-stacked-sync-lower-rework-copies, tip ead008d4ed2c3b553c909d55ce6227d7a2685b8c
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-044-stacked-sync-lower-rework-copies

## Files
- tests/acceptance/test_checkout.py: new `SimplifyRebaseOnCopyOfLowerReworkTest` (3 tests: identical, context, conflict).
- commands/manage.md: Batch gate step 2, rebase-drops clause, abort-and-report rule, batch-stop handling.
- CHANGELOG.md: Unreleased entry.

## Tests
- New: 3/3 pass. Full acceptance suite: 270 pass. Lint (bash -n, py_compile) ok; shellcheck not run by me beyond the lint command (no script changed).
- Each test asserts: copy patch-id equals/differs from the lower rework's; own-commit lists (1 each) unchanged by both syncs; both syncs print `updated`; upper `git cherry` `+` list is exactly the copy ("rework"); then step 2 sequence. Identical and context: `eng-1..eng-2` is exactly `["upper"]`. Conflict: rebase exits non-zero, after `rebase --abort` tip equals pre-rebase tip and no `rebase-merge` dir.
- Construction deviation: the three sub-cases are separate test methods (one scratch repo each) sharing `run_case`, not subTests, because the cases reuse branch names.
- Context case edits upper line 6 (lower rework line 4): line 5 conflicted at cherry-pick.
- No pre-existing test edited. No Bug ticket regression.

## Mutation checks (all undone, file restored from backup)
- conflict case amend=False: conflict test fails at the patch-id differs assertion (setup precondition).
- removed `checkout.sh fetch` of the lower in step_two: all three fail (identical/context: `['upper','lower moved'] != ['upper']`; conflict: rebase exit `0 == 0`).
- Rebase with fork point replaced by `eng-1` (no-op rebase): all three still pass. This break does not reach the drop logic, so it proves nothing; no test rewritten.

## Doc claims
- manage.md step 2: "The rebase drops an upper commit whose change is already on the lower branch (such as a copy of a lower rework)." True for identical and context cases (tests).
- manage.md: "When `git rebase --onto` exits non-zero, run `git -C <upper checkout> rebase --abort`, confirm ... pre-rebase tip, simplify no further branch, and report the upper branch and the commit that did not apply." and the batch-stop sentence ("tasks stay `tested`, nothing is pushed, cause under Needs you, filed on the board when `questionBoard` is true") match the ticket text.
- CHANGELOG entry describes the same rule and the test.

## Agreement check
`agents/rebase.md` (own scratch, aborts and leaves unpushed on a conflict), step 4 re-check, Rebases, and greps of commands/agents/pipelines/references/docs/README found no contradicting statement; no change made.

## Gates
Codegen/build: none set. Lint: ok. No script changed; scripts/checkout.sh untouched. Invariants: Rules agree across agents upheld (grep above); Merging stays gated: no merge/PR path touched.

## Unverified assumptions added
None. The ticket's three git behaviors held in the new test (git on this machine).

## Out-of-scope findings
None. The sync and checkout.sh behaved as the ticket describes.
