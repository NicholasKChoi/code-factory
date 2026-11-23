# ENG-147: Stop pipe-into-`grep -q` guards from failing on SIGPIPE under pipefail

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (`scripts/state-version.sh` matches its `Paths:`); Merging stays gated (`scripts/**`); No owner answer is lost (the bot entry point `bot/run.py` is what `bot_pid` identifies; the bot itself is not changed)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (`bot_pid` in scripts/question-bot.sh; the guards in scripts/state-version.sh and scripts/upgrade-plan.sh; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: RCA `reports/ENG-147-rca.md` (confirmed), debugger report `reports/ENG-147-debugger-2.md`

## Context

`question-bot.sh start` intermittently fails on CI with "the bot runs outside this session's view" because `bot_pid` judges the live bot not ours, so `stop()` sends no kill and the bot keeps `bot.lock`. A user can hit the same false verdict in `status` and in start's "running (pid ...)" output.

### Cause (from the RCA)

`scripts/question-bot.sh:bot_pid` runs `tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q 'bot/run.py'` under `set -euo pipefail`. When `grep -q` matches and exits before `tr` finishes writing, `tr` dies of SIGPIPE, pipefail makes the pipeline return 141, and `bot_pid` returns 1 for the live wrapper. `stop()` then sends no signal, waits 5 s for a lock the bot still holds, and prints the message above.

### Evidence

Diagnostic CI run 45088916511: 3 failures in 100 loops, each with the recorded pid equal to the live lock holder, `bot_pid` failing and `kill=none`; re-running the pipeline showed PIPESTATUS `141 0` once. Locally 3000 runs of the pipeline never failed, so only the CI runner shows the timing. Failing runs 45075337630 and 45077496497 had the same scripts as main.

### Ruled out

Local nondeterminism, code drift, a stale or wrong pid in `bot.pid`, a wrapper that is not a group leader, a lock holder outside the bot's group, a slow death past the 5 s wait, and a cmdline missing the bot entry point (all per the RCA).

The same shape, a command piped into `grep -q` under `set -euo pipefail` whose status decides a branch, is also in `scripts/state-version.sh` (`head -5 "$f" | grep -q 'required: yes' && kind=required`, so a required migration can be reported optional) and `scripts/upgrade-plan.sh` (`head -5 "$file" | grep -q 'unattended: no'`, so a migration that needs the owner can be let through). The audit at the base (`git grep` for `grep -q` in `scripts/`) found no other pipe into `grep -q`; the here-string uses in `question-bot.sh` and `rebase.sh` have no producer process and are not affected.

Docs: `docs/guide.md` (the question bot section, `question-bot.sh start|stop|status`); it describes the commands correctly and needs no change.

## Scope

- `scripts/question-bot.sh:bot_pid`: test `/proc/$pid/cmdline` without a pipe (for example `grep -qaF` on the file, since cmdline holds NULs, or read it into a variable and match with a pattern test). Keep the behavior: print the pid only when the recorded pid is numeric and its cmdline names the bot; return 1 otherwise, including when `/proc/$pid/cmdline` is missing.
- `scripts/state-version.sh` (the `kind` check inside the migrations loop) and `scripts/upgrade-plan.sh` (the `unattended: no` check in the loop over versions): test the first five lines of the migration file without a pipe into `grep -q`, with the same result as today for every file.
- Tests (acceptance harness, `tests/acceptance/fixture.py` style). For each of the three guards, a test that makes the old pipeline's producer exit by SIGPIPE deterministically: put a shim for the producer command (`tr` for `bot_pid`, `head` for the other two) first on `PATH` that writes the matching text, waits, then writes more, so the old code fails every time at the base. Examples of where they go: `tests/acceptance/test_question_bot_stale.py` (`BotCase`) or `test_question_bot_service.py` for `bot_pid` via `question-bot.sh status` or start/stop against a live fake bot whose cmdline contains `bot/run.py`; `tests/acceptance/test_upgrade_plan.py` for `upgrade-plan.sh`; a new `tests/acceptance/test_state_version.py` for `state-version.sh`. Existing tests keep their assertions.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** the `test_allow_coverage` failure in run 45047532107 (unrelated); the `debug/ENG-147` branch (the manager deletes it); `grep -q` on here-strings; a lint or search check over `scripts/` for the pattern.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `bot_pid` reports the recorded pid for a live process whose cmdline names the bot entry point even when a `tr` earlier on `PATH` writes the match and then more output after a delay; a regression test covers it and fails at the base (where the `tr | grep -q` pipeline returns 141), and a mutation that restores a pipe from a slow producer into `grep -q` fails it.
- [ ] `bot_pid` still returns 1, printing nothing, for a non-numeric `bot.pid`, a missing `bot.pid`, a pid that is not live, and a live pid whose cmdline does not name the bot; a test covers each case and fails if any of them is reported as the bot.
- [ ] `state-version.sh` still marks a migration `required` only when its first five lines contain `required: yes`, and still marks one `optional` otherwise (a marker on line 6 stays `optional`); a regression test with a slow `head` shim fails at the base, which reports a required migration as `optional`.
- [ ] `upgrade-plan.sh` still prints `stop <file>` and ends its list at the first migration whose first five lines contain `unattended: no`; a regression test with a slow `head` shim fails at the base, which lists past it.
- [ ] No INVARIANTS.md regressions

## Open questions

none
