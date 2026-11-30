# Tech-lead report: ENG-186 (batch ENG-186-ENG-186)

Decision: no blockers, no untested hotspots. PR opened.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/280 (base main), new, head b3e903f6c3ac139ea7208c5929be9d65f7ff4aab

## Merge risk
**medium** - changes the `--settings` value of every loop session and adds a hook that can deny agent launches (public CLI surface); backward-compatible, and a revert undoes it.

## Review focus
- `scripts/agent-cap-guard.sh:26-49` - a wrong deny set or a non-fail-open path blocks every launch in a pass, or lets an over-cap launch through - check the case list against the resumable-state rule and that every non-over outcome exits 0 silently - pinned by `tests/acceptance/test_agent_cap_guard.py`: test_start_of_unit_agents_are_denied_over_the_cap, test_other_agents_are_allowed_over_the_cap, test_bad_input_allows_the_launch
- `scripts/drive-loop.sh:244-250` - the merged settings JSON must keep `enabledPlugins` and the quoted hook path, and must not reach the driver args - pinned by `tests/acceptance/test_drive_loop.py`: test_session_flags_and_env, test_driver_env_and_claude_args

## Reviewed
`git merge-base origin/main HEAD`...b3e903f, 7 files, +226/-12 (scripts/agent-cap-guard.sh, scripts/drive-loop.sh, commands/manage.md, docs/guide.md, pipelines/debug.md, two acceptance test files).

## Notes
- The ticket's Unverified assumptions (Claude Code hook behavior under `--settings`) are listed as Preview checks in the PR body.
- The PR body carries `Fixes #241`, since ENG-186 is the only ticket naming it.

## Verdict
verdict: OPENED
pr: ENG-186 280 b3e903f6c3ac139ea7208c5929be9d65f7ff4aab new
