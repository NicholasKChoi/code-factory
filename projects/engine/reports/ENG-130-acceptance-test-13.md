# ENG-130 acceptance-test 13

Verdict: PASS. Tip 9ab1c6ea5e37d5f7fcde5bed5ee676153489cc4b. No tests written and no commit made: the
spec row the diff adds (tests/acceptance/test_allow_coverage.py, code-repo.sh call in
test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs) already covers the
allow.sh rule. The other changes are prompt/doc text, which the project forbids testing.

## Run
- `python3 -m unittest discover -s tests/acceptance` in the task checkout: 571 tests, OK (239 s).
  No acceptanceSetup is set.

## Mutation checks (scratch `mutate-ENG-130`, tip, task checkout clean so nothing to copy; no provisioning needed)
Control: the test passes unmutated. Run with `-p test_allow_coverage.py -k test_base_rules`.
All breaks in scripts/allow.sh, rule `Bash(bash $scripts/code-repo.sh *)` (line 62):
1. Deleted the rule: failed on `problems(calls, base, {}) == []` ("bash code-repo.sh: no allow.sh rule matches").
2. Narrowed to `code-repo.sh)` with no argument wildcard (realistic wrong form): same assertion failed
   (the call passes arguments).
3. Renamed to `coderepo.sh *` (wrong script name): same assertion failed.
The `len(calls) == 8` assertion guards the collector finding the new call; it is not production
code behind allow.sh, so no allow.sh break reaches it. Left as is (it fails if the call line stops
parsing as a call).
Each break was reset with `git checkout -- scripts/allow.sh` and `git diff --exit-code` was clean.
The scratch was removed. Task checkout status listing (empty) and tracked-diff hash
(e69de29bb2d1d6434b8b29ae775ad8c2e48c5391) are identical before and after.

## Lint
`commands.lint` ran clean (no output, shellcheck absent or passing); no files changed.

## Failures
None. Criteria not expressible in this harness: the research.md/init.md/upgrade.md wording changes
(prompt text; tests on wording are forbidden by CLAUDE.md).
