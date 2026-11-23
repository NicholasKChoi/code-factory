# ENG-147 implementer report

- Ticket ENG-147, branch eng-147-bot-pid-sigpipe-under-pipefail, tip 6d8a38d2bba2c3788d289bff5921b99bc8d4c754 (two commits on be6567d).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-147-bot-pid-sigpipe-under-pipefail

## Files
- scripts/question-bot.sh: bot_pid tests `/proc/$pid/cmdline` with `grep -qaF 'bot/run.py' file`, no pipe.
- scripts/state-version.sh, scripts/upgrade-plan.sh: `[[ $(head -5 "$f") == *'marker'* ]]` replaces the pipe into grep -q.
- tests/acceptance/fixture.py: `slow_shim(dir, name, args_test)` helper (shim prints real output, sleeps 1s, prints more; other calls exec the real command). The head shim passes through every call but `head -5 <file>`, so `head -1` in state-version.sh is untouched.
- tests/acceptance/test_question_bot_pid.py (new), test_state_version.py (new), test_upgrade_plan.py (one test added).
- CHANGELOG.md: one Unreleased entry.

## Tests
- New/changed files, run singly: test_state_version.py 2 OK; test_upgrade_plan.py 11 OK; test_question_bot_pid.py 3 OK (command: `python3 -m unittest discover -s tests/acceptance -p <file>`). test_question_bot_*.py 24 OK. `commands.unit` 113 OK (36 skipped, no discord.py). The full acceptance suite was not run (acceptance-test's).
- Invariants encoded: a producer dying of SIGPIPE after the match does not flip the verdict (all three guards); marker on line 5 required, line 6 optional; bot_pid reports only a numeric, live, bot-named pid (non-numeric `self`, empty, dead pid, live non-bot, missing pid file each tested through `status`).
- Pre-existing tests edited: none (one test added to test_upgrade_plan.py; existing assertions untouched).
- Doc claims: CHANGELOG entry says bot_pid, state-version.sh and upgrade-plan.sh "each now tests the text without a pipe"; true per the three diffs.
- Pinned outputs: none.

## Bug regression at base
The mutation below that restores each base pipeline is the base behavior; each regression test failed there on its own assertion (a separate regress-ENG-147 scratch was not created, the same code was reproduced in the mutate scratch):
- bot_pid: `AssertionError: 'running (started from another session...' != 'running (pid N)'` in test_a_tr_that_keeps_writing_after_the_match_does_not_hide_the_bot.
- state-version.sh: `a.md optional != a.md required` in test_a_head_that_keeps_writing_after_the_marker_does_not_hide_it.
- upgrade-plan.sh: list ran past the stop (no `stop <file>`) in test_a_head_that_keeps_writing_after_the_marker_does_not_hide_the_stop.

## Mutation checks
All in scratch mutate-ENG-147 (branch tip plus the test commit), no dependency install needed (stdlib only); each break reset with `git checkout -- <file>` plus `git diff --exit-code`.
- question-bot.sh:44 restore base `tr | grep -q` pipeline (rejected alternative / base): fails the slow-tr test.
- question-bot.sh:44 `grep -qaF ''` : fails the "live, not the bot" row.
- question-bot.sh:44 regex widened to `[0-9a-z]+`: fails the "non-numeric" row ("self"; `/proc/self/cmdline` is grep's own and names the bot). First draft used "abc", which no break failed, so it was replaced.
- question-bot.sh:43 `|| return 1` replaced by `pgrep -f bot/run.py` fallback: fails the missing pid file test.
- question-bot.sh:44 `|| return 1` -> `|| true`: fails the non-numeric, empty, not live, and live-not-bot rows.
- state-version.sh restore base pipeline: fails the slow-head test.
- state-version.sh `head -6`: fails the line 5/6 test; `head -4`: fails the line-5 row; `&&` -> `||` flip: fails both.
- upgrade-plan.sh restore base pipeline: fails the slow-head test.
- Task checkout before and after: status empty, tracked-diff hash e69de29b... both times (match). Scratch removed.

## Build/lint
No codegen or build. Lint pieces run: `bash -n scripts/*.sh`, py_compile of tests/acceptance/*.py, `shellcheck -S warning scripts/*.sh`: clean.

## Other
- Invariant check: no migration or state format change; scripts call no gh pr command; bot code untouched.
- Unverified assumptions added: none.
- Out-of-scope findings: none.
- Status: needs_review
