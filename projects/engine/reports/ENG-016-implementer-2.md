# ENG-016 implementer 2 (rework 1)

- Branch eng-016-checkout-sh-prefix-git-errors, tip 6c43d70936112a7a2b46a6288f5210cf78e9cd6a, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-016-checkout-sh-prefix-git-errors
- Files: tests/acceptance/test_checkout.py (status, diff, ls-files tracked, ls-files others, cherry tests folded into `test_failing_reads_print_only_prefixed_lines`, a subTest table of (name, setup, pattern, expected exit) with one branch per row; the branch-listing test became a third pattern in the drop-pair table, renamed `test_failure_in_the_clone_ref_steps_fails_the_command`); CHANGELOG.md (stray blank line removed). scripts/checkout.sh untouched.
- Kept: merge-base and symbolic-ref probe tests, the git_q table, the convert rev-parse test (separate because its command is `convert`, not `task`).
- Tests: tests/acceptance/test_checkout.py 139 passed. Lint (bash -n, py_compile, shellcheck -S warning) clean.
- Mutation: changed `git_p -C` to `git -C` at scripts/checkout.sh lines 333 (status), 354 (ls-files others), 379 (cherry); the table failed on those three rows with "unprefixed stderr line: 'RAWGIT boom'". Undone via git checkout.
- Doc claims: none added.
- Existing tests edited: the folded tests above only; assertions preserved per row (exit code where it had one, raw line prefixed).
- Ticket: both Required-fixes boxes ticked.
- Status: needs_review
