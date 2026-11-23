# ENG-147 root cause: test_question_bot_service RespectManual.test_not_manual_starts fails intermittently on CI

- **Status**: confirmed
- **Passes**: 1 of 6; board round trips 0 of 3
- **Debug branch**: deleted (was debug/ENG-147)
- **Ticket**: tickets/ENG-147-bot-pid-sigpipe-under-pipefail.md

## Symptom

`tests/acceptance/test_question_bot_service.py` `RespectManual.test_not_manual_starts` fails intermittently on CI (seen on #190 and #192): `question-bot.sh start` exits 1 with "the bot runs outside this session's view". Passes locally. Also seen once: `test_allow_coverage` failed on #192 (run 45047532107), passed on rerun.

## Evidence

- BACKLOG.md (debug) item, source: manager drive pass 2026-11-22.
- Ticket report reports/ENG-147-ticket-1.md: failing attempts were run 45075337630 a1 (`[manual without the option]`) and run 45077496497 a1 (`[no field]`); the message comes only from `stop()` in `scripts/question-bot.sh`, reached from `start()` when the board set changes.
- Failing attempt SHAs 1564d3f and 177f350 have the same `scripts/question-bot.sh`, `test_question_bot_service.py`, `test_question_bot_stale.py`, and `fixture.py` as origin/main (git diff, pass 1). The flake is in current code.
- `.github/workflows/ci.yml` runs on `pull_request` and `push: main` only; a branch push can enable its own run by adding a workflow file (push events read the workflow at the pushed commit).
- Local: 20 parallel runs of the test pinned to one CPU, all pass (pass 1).
- Diagnostic CI run 45088916511 (debug/ENG-147): 4 shards x 25 loops of `test_question_bot_service` + `test_question_bot_stale`: 3 failures in 100. Every failure printed (`[debug ENG-147]` lines):
  - `recorded=<pid>` equals the lock holder: a `bash` with ppid 1 and pgid = sid = pid (the setsid wrapper, a correct group leader), plus its child `sleep` in the same group, both holding fd 7 on bot.lock.
  - `bot_pid=fail proc=yes` with cmdline 419 or 474 bytes, and `kill=none`: no signal was sent, so the lock stayed held for the whole 5 s wait.
  - Re-running bot_pid's pipeline `tr '\0' ' ' < /proc/<pid>/cmdline | grep -q 'bot/run.py'` right after, its PIPESTATUS was `141 0` once (tr killed by SIGPIPE, grep matched) and `0 0` twice (the transient failure did not recur).
  - Two failures were in `StaleBotCase.test_restarts_after_bot_change` and one in `RespectManual.test_not_manual_starts [no field]`: any restart can hit it.
- Local: 3000 runs of the same pipeline against a live bash with a matching cmdline: all `0 0` (pass 1). The SIGPIPE timing shows on the CI runner only.

## Hypotheses

1. (confirmed) `bot_pid` fails intermittently on a live, correct wrapper because its `tr | grep -q` pipeline runs under `set -o pipefail`: `grep -q` exits on the first match, a later `tr` write gets SIGPIPE, the pipeline returns 141, `bot_pid` returns 1, `stop()` sends no kill, and the bot keeps the lock.

## Ruled out

- Plain local nondeterminism - 30 parallel local runs pass (ticket report), 20 runs on one CPU pass (pass 1).
- Code drift between the failing runs and main - identical files (pass 1).
- Wrong or stale pid in bot.pid - the recorded pid is the live lock holder in all 3 CI failures (run 45088916511).
- Wrapper not a group leader / `setsid` forking - holder stat shows pgid = sid = recorded pid (run 45088916511).
- A lock holder outside the bot's process group - only the wrapper and its child hold the lock (run 45088916511).
- Slow death past the 5 s wait - `kill=none`: no kill was ever sent (run 45088916511).
- Cmdline missing `bot/run.py` - re-check of the same pid matched (grep status 0) in all 3.

## Cause

`scripts/question-bot.sh:bot_pid`: `tr '\0' ' ' 2>/dev/null < "/proc/$pid/cmdline" | grep -q 'bot/run.py'` under `set -euo pipefail`. When `grep -q` matches and exits before `tr` finishes writing, `tr` dies of SIGPIPE, pipefail makes the pipeline fail with 141, and `bot_pid` reports "not our bot" for the live bot. `stop()` then sends no signal, waits 5 s for a lock the bot still holds, and prints "the bot runs outside this session's view". Confirmed by the `[debug ENG-147]` line `pipe=141 0` on the live wrapper in run 45088916511. Two other failures showed the same state (live correct wrapper, `bot_pid=fail`, `kill=none`) with the re-check passing, which is what a timing race looks like; the run shows no other way for bot_pid to fail on that pid.

## Why it escaped

The ticket author ruled SIGPIPE out by reasoning that `tr` writes a short cmdline in one write, so `grep -q` cannot exit before it. That does not hold on the CI runner (why `tr` writes after grep exits there is not known and does not matter for the fix). Locally the pipeline never failed in 3000 tries, so no local run or review could see it. The same pattern is in `status` (`elif pid=$(bot_pid)`) and in start's "running (pid ...)" output, so a real user can also see a false "runs outside this session's view" or a "?" pid.

## Fix direction

Remove the pipeline from `bot_pid` so SIGPIPE cannot fail it: match the file directly, e.g. `grep -qaF 'bot/run.py' "/proc/$pid/cmdline"` (`-a` because cmdline holds NULs), or read it into a variable first and test with `[[ ... == *bot/run.py* ]]`. Check the rest of `scripts/` for the same `... | grep -q` under pipefail on a guard whose failure changes behavior. A test: call `bot_pid`'s check many times (for example 500) on one live wrapper and assert it never fails. That cannot fail locally, where the race never fires, so it counts as a regression guard only on CI; mutation-checking it locally needs a forced SIGPIPE, such as a producer that writes the match and then a second chunk after a delay. Delete branch debug/ENG-147 (it has its own CI workflow) once the fix ticket exists.

## Owner repro steps

## Pass log

- Pass 1 (2026-11-22): read question-bot.sh, its tests, ci.yml, and the failing CI logs; local stress gave no repro; pushed diagnostic branch debug/ENG-147 (stop() logs bot_pid result, kill result, lock holders; a self-triggering workflow loops the bot tests 100x); CI reproduced 3/100 with a live correct wrapper, bot_pid failed, no kill, and one `tr` SIGPIPE (141) captured. Cause confirmed.
