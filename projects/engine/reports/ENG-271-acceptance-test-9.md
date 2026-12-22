# ENG-271 acceptance-test report 9

Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-271-port-small-three`, tip `ca6d284ce1985ae3c63510986294ee96ee3f6dfb`.

## Tests written
None. The diff's own specs already cover every criterion observable through the boundary:
- `tests/acceptance/test_agent_foreground_guard.py`: payload classes, fail-open inputs, deny bytes against the archived `.sh`.
- `tests/acceptance/test_tree_record.py`: hash equality with the archived `.sh` for each tree kind (including the raw non-UTF-8 name under `core.quotePath false`), hash-change cases, exit 1 and 2 cases, usage line.
- `tests/acceptance/test_pr_comments_model.py` with `models/pr-comments.json`: argv and order of the six `gh` calls, PR number in each `--jq` filter, `gh` failure exit code with no later call, no arguments exit 1, no PRs and no `gh` call.
- `tests/acceptance/test_retro_gather.py` and `test_drive_loop.py`: resolver and hook-command criteria.

No duplicate was added. This is a rework pass; the only change since the last review is the `tree-record.py` bytes fix, and its row is already in `test_hash_equals_the_shell_original_for_each_kind_of_tree`.

## Run (setup is empty; each command ran through `run.sh` in the task checkout)
- `test_tree_record*.py`: 27 tests, OK
- `test_agent_foreground_guard*.py`: 25 tests, OK
- `test_pr_comments_model.py`: 12 tests, OK
- `test_retro_gather.py`: 53 tests, OK
- `test_drive_loop.py`: 82 tests, OK
- `test_allow_coverage.py`: 20 tests, OK

No failures. No skipped tests were reported by any run (every run ended `OK` with no skip count). Commit SHA: none made; the branch tip is unchanged.

## Mutation checks
None required: I added no test, row, claimed case, or assertion and changed none. No scratch was created, so there is no tree-record before and after pair. The task checkout `git status` was clean.

## Criteria not expressible in this harness
The PreToolUse hook's real invocation by Claude Code (ticket "Unverified assumptions") has no test.

## Verdict
verdict: PASS
tip: ca6d284ce1985ae3c63510986294ee96ee3f6dfb
