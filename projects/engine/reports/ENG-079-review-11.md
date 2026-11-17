# ENG-079 review 11 (delta)

Verdict: **APPROVE**

Mode: delta, from ef8fb405bea756dfc7125b0e5aab415f673929a9 (passed by review-9 except for the fixture finding) to tip 4b7630ecaf90fc280cac0e6faa5775deab06d749. The delta touches only tests/acceptance/test_question_bot_stale.py (+42/-44).

## Blocking findings

None.

## Rework 1 Required fixes

- [x] ScratchCase with `with_state = False`, following tests/acceptance/test_lock.py: `StaleBotCase(ScratchCase)` with `with_state = False` (lines 10-11), and `super().setUp()` called first. The plugin is installed into `self.s.code` (`install_in_repo`) and committed with `self.s.git("add"/"commit")` and `self.s.commit(...)`. The hand-written `sh`, `commit`, and `init_repo` helpers and the `-c user.name/-c user.email` flags are gone.
- [x] The no-git-ancestor case uses `os.path.join(self.s.root, "plugin")` as the root. `self.env = dict(self.s.env, XDG_DATA_HOME=..., XDG_CONFIG_HOME=..., CODE_FACTORY_DISCORD_ENV=..., CODE_FACTORY_BOT_LOGIN_WAIT="10")`, so git runs with the fixture's GIT_CONFIG_GLOBAL and GIT_CONFIG_NOSYSTEM, TMPDIR, and XDG_STATE_HOME, and without the removed CODE_FACTORY_* variables. `INVOCATION_ID` is still popped.
- [x] All four cases are kept and their assertions are unchanged:
  - restarts_after_bot_change: started, then a bot/run.py commit, then started.
  - unchanged_head_keeps_running: started, then running.
  - change_outside_bot_keeps_running: started, then a non-bot commit, then running. The non-bot file is now the scratch's existing README.md instead of README. It is still outside bot/, so HEAD:bot is unchanged, and the case can still fail if the signature ever hashes the whole HEAD.
  - no_git_ancestor_still_starts: the precondition still asserts that `git rev-parse --git-dir` fails, then started, then running. It now runs under the scratch env.

Cleanup order is correct. ScratchCase registers `s.cleanup` first and `install` registers `stop` later, so LIFO runs `stop` before the tree is removed.

## Acceptance criteria

The delta tags no `(rework N)` or `(respec N)` criteria beyond Rework 1. The criteria review-9 passed stand: the production code is unchanged since ef8fb40.

## Invariants touched

None. The delta is test-only.

## Lint

`commands.lint` (bash -n, py_compile including tests/acceptance/*.py, shellcheck -S warning) exits 0 with no output.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Test bar (whole-branch test diff)

The only test file on the branch is tests/acceptance/test_question_bot_stale.py, which the branch adds. Each test can still fail against the production change it guards, as review-9 established. Moving it onto the fixture does not change any precondition.

## Non-blocking notes

- In the no-git-ancestor precondition, `subprocess.run` is called directly rather than `self.s.git`. That is necessary: `self.s.git` uses `check=True`, and this check expects git to fail. It does pass `env=self.env`.

## Coverage

- Reviewed: `git diff ef8fb40..HEAD` (tests/acceptance/test_question_bot_stale.py), against tests/acceptance/fixture.py and tests/acceptance/test_lock.py (exemplar), with test_push.py and test_checks_evidence.py as other `with_state = False` siblings.
- Also read scripts/question-bot.sh:82-87 (signature from HEAD:bot) to confirm the README.md change stays outside bot/.
- Per the gate rules, no acceptance tests were run. UI inspection is not applicable: there is no UI and `commands.preview` is empty.
