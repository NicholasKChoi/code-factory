# Tech-lead report: batch ENG-016-ENG-016

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/61, base main, new, head 6c43d70936112a7a2b46a6288f5210cf78e9cd6a (draft)

## Merge risk
**low** - a revert fully undoes it, no CLI, config, or exit-code change, and it touches none of the `criticalPaths` symbols (`read_rows`, `judge_checkout`, `clear_scratch_path`); acceptance tests pin the changed output.

## Review focus
No hotspots: failure-path output only, and every changed line has an assertion. The `on_err` mapping (`scripts/checkout.sh:79-88`) is pinned by `tests/acceptance/test_checkout.py`: `test_failed_git_q_names_the_git_call_in_one_failed_line`; the pipe ends and the convert read by `test_failure_in_the_clone_ref_steps_fails_the_command` and `test_failing_git_common_dir_read_in_convert_is_prefixed`.

## Reviewed
Commits 6bb2f97, 6c43d70 over origin/main. CHANGELOG.md (+1), scripts/checkout.sh (+36/-15), tests/acceptance/test_checkout.py (+125). No invariant violation, irreversibility, or security issue. No open question answered.

## Non-blocking notes
- `on_err` maps any unhandled `return ...` to the last `git_q` call. The other `return 1` sites in checkout.sh are predicate helpers used in conditions, so they never reach the trap today; a future unhandled one would print a stale git call.
- `gh pr edit` fails here on the GitHub classic-projects deprecation error; the PR body was set through `gh api PATCH` instead. Body copy: reports/pr-61-body.md.
- Scratch tech-lead-ENG-016-ENG-016 removed.
