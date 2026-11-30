# ENG-200 implementer report 7 (Rework 2)

- Ticket: ENG-200. Branch: eng-200-lint-bad-path-argument. Tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e (no new commit; the only Required fix is a recorded mutation break, no file changed).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-200-lint-bad-path-argument (clean, no uncommitted changes).

## Files touched

None. The Rework 2 fix asks for a break record only. I ticked nothing in the ticket file (the ticket is not mine to edit beyond the checklist; the box stays for the manager to close on review).

## Rework 2 required fix

Break for the `--spec` subTest row of `test_flag_without_value` (test_ticket_lint_args.py:46-47).

- Break: `scripts/ticket-lint.py:550` `if i + n >= len(argv):` changed to `if n == 1 and i + n >= len(argv):`. The ticket names line 549; the condition sits at line 550 at this tip.
- Command: `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_args.py -k test_flag_without_value`, run in the `mutate-ENG-200` scratch.
- Result: the `flag='--spec'` subTest fails at `tests/acceptance/test_ticket_lint_args.py:31` (`AssertionError: 0 != 2`), called from :47. The `--spec repo` row (:48) also fails, at :31 (`1 != 2` with a traceback), as the earlier :48 break showed.

## Mutation checks

`mutation-items.sh` line: `at 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e 722ddcf212081fb3`. I ran it again at the final tip and the hash is identical, so no test file changed since the table in ENG-200-implementer-5.md was built.

The table in ENG-200-implementer-5.md stands for every row except the `:46-47 --spec` row. That row's "covered by the :48 break" entry is replaced by this one:

| Item (file:line) | Break | Alternative | Assertion that failed |
|---|---|---|---|
| test_ticket_lint_args.py:46-47 `--spec` row | scripts/ticket-lint.py:550 `if i + n >= len(argv):` to `if n == 1 and i + n >= len(argv):` (`ok --spec` goes from exit 2 to exit 0) | `--spec` exempt from the missing-value check | test_ticket_lint_args.py:31 (`0 != 2`) in the `flag=--spec` subTest |

- The break ran in the `mutate-ENG-200` scratch, not in the task checkout. I reset it with `git checkout -- scripts/ticket-lint.py` and `git diff --exit-code` was clean. The scratch was removed.
- `tree-record.sh` on the task checkout, before and after: both `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, so they match.
- Provisioning: none needed (stdlib Python only; committed state was already in the scratch).

## Other

- Codegen, build, lint, unit: not rerun. No file changed since the last pass.
- Doc claims: none added or changed.
- Pre-existing tests edited: none.
- Unverified assumptions added: none.
- Invariant check: no code changed, so no invariant is affected.
- Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
