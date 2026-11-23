# ENG-147 review 6

Verdict: **APPROVE**

Branch eng-147-bot-pid-sigpipe-under-pipefail, tip 6d8a38d2bba2c3788d289bff5921b99bc8d4c754, base origin/main (be6567d). Full review (first review of this ticket). Scratch: review-eng-147-bot-pid-sigpipe-under-pipefail.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. bot_pid with a slow `tr` on PATH: **pass**. `scripts/question-bot.sh:44` now runs `grep -qaF 'bot/run.py' "/proc/$pid/cmdline"` with no pipe. `test_question_bot_pid.py::test_a_tr_that_keeps_writing_after_the_match_does_not_hide_the_bot` puts a `tr` shim (real output, `sleep 1`, `echo more`) first on PATH. At the base, `grep -q` exits on the first write and the shim's second write gets SIGPIPE, so the status line reads "started from another session". The implementer's record shows that failure on the status assertion, and the rejected-alternative mutation (restoring the base `tr | grep -q` pipeline) fails the test. The shim's `echo` is a bash builtin, and Python's `subprocess` restores SIGPIPE to its default in children, so the shim does die of SIGPIPE. The wrapper's cmdline holds `bot/run.py` (the `bash -c` script text in `question-bot.sh:154-161`), and `setUp` asserts that holds before the case.
2. bot_pid returns 1 for non-numeric, missing, not-live, and live-not-bot pids: **pass**. Covered by the table `test_a_recorded_pid_that_is_not_the_bot_is_not_reported` (rows: non-numeric, empty, not live, live not the bot) and by `test_a_missing_pid_file_is_not_reported`. Each row has a failing break in the record:
   - non-numeric `self`: regex widened to `[0-9a-z]+`. This works because `/proc/self/cmdline` is grep's own command line, which contains the pattern.
   - empty: `|| return 1` changed to `|| true`, which prints `running (pid )`.
   - not live and live not the bot: `|| true`, and `grep -qaF ''`.
   - missing file: a `pgrep` fallback.
3. state-version.sh `required` only in the first five lines, `optional` otherwise; slow-head regression: **pass**. `scripts/state-version.sh:20` is `[[ $(head -5 "$f") == *'required: yes'* ]]`, the same match as the old pipeline (a literal pattern that cannot span lines, and an empty result when `head` fails). `test_state_version.py` covers lines 1, 5, and 6 and a `required: no` file in one test. A second test runs a `head -5 <file>` shim (`head -1` on stdin passes through). Breaks:
   - `head -4`: fails the line-5 row.
   - `head -6`: fails the line-6 row.
   - `&&` flipped to `||`: fails the line-1 row, the `required: no` row, and the slow test's `other optional` row.
   - base pipeline restored: fails the slow test.
   The base-run record shows `optional != required`.
4. upgrade-plan.sh stops at the first `unattended: no`; slow-head regression: **pass**. `scripts/upgrade-plan.sh:63` uses the same form. In the new `test_a_head_that_keeps_writing_after_the_marker_does_not_hide_the_stop`, the base lists past the stop. state-version.sh would also mislabel 002's kind at the base, but the expected list differs from the base output either way. The record shows the base pipeline restored in upgrade-plan.sh alone fails the test.
5. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- State upgrades are never skipped (`scripts/*state*.sh`): **holds**. No change to the REPO.md format or the state layout. The kind check gives the same verdict as before for every text file and is now correct under SIGPIPE.
- Merging stays gated (`scripts/**`): **holds**. No gh calls added.
- No owner answer is lost (`bot/**`): **not touched**. The bot is unchanged, and `stop()` now reliably finds the wrapper's pid.
- Rules agree across agents, and Plugin paths stay portable: no prompt files in the diff.

## Bug regression record

The implementer did not run the tests at the base SHA itself. They ran them in the mutate scratch against the restored base pipelines, which is the base code for all three guards, since the new tests and `slow_shim` exist only on the branch. Each failure was on the assertion that names the bug (listed above). The fix lands at the cause the RCA names, the pipe into `grep -q`. Accepted.

## Pre-existing tests

None of their assertions were edited. `test_upgrade_plan.py` gained one test and an import.

## Doc claims

The CHANGELOG entry (one, under Unreleased) matches the code: `stop` sending no signal and printing the "outside this session's view" message is the `stop()` path at `question-bot.sh:48-60`. All three checks now run without a pipe. Nothing else changes in docs; `docs/guide.md` needs no change, per the ticket.

## Lint

`bash -n` passed on scripts/*.sh and migrations/*.sh, `py_compile` passed on bot, scripts, and tests/acceptance, and `shellcheck -S warning` passed. All clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- `test_question_bot_pid.py` subclasses `BotCase` from `test_question_bot_stale.py` and puts its cases in a subTest table, like its siblings.
- `slow_shim` lives in the shared `fixture.py`.
- The script edits keep each file's style.
- No ticket ids in code or commit messages.
- A search of `scripts/` finds no remaining pipe into `grep -q`.

## Non-blocking notes

- `tests/acceptance/test_state_version.py:12-30` rebuilds what `UpgradePlanCase` in `test_upgrade_plan.py:17-45` already provides: the plugin copy, the migrations dir, the `migration()` helper, a stateVersion 0 state, and `run_script`. `test_question_bot_pid.py` already imports a Case from a sibling module, so `StateVersionCase` could subclass `UpgradePlanCase` and drop about 15 lines.
- `test_upgrade_plan.py:88` repeats the `[[ $1 == -5 && $# -eq 2 ]]` literal, which `test_state_version.py:9` names `HEAD5`. The two could share it.
- The regression tests rely on `grep -q` exiting within the shim's 1 s sleep. That is effectively deterministic, and the ticket prescribes this shape, but a very loaded runner could in principle let the base pass.

## Coverage

- Reviewed in full: scripts/question-bot.sh (`bot_pid`, `stop`, `start`, `status`), scripts/state-version.sh, scripts/upgrade-plan.sh, tests/acceptance/fixture.py (`slow_shim`), test_question_bot_pid.py, test_state_version.py, test_upgrade_plan.py (new test plus `UpgradePlanCase`), test_question_bot_stale.py (`BotCase`), and CHANGELOG.md.
- REPO.md Review checklist: applied the Every diff and Scripts sections; no destructive step is involved. REVIEW.md is absent, and there is no design doc (Milestone none).
- No UI, so no inspection. No acceptance tests were run, per the role.
