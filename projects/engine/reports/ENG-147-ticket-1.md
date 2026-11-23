# ENG-147 ticket author report

Result: no ticket written. The cause is not known after reading the code, the CI logs, and a local stress run. I did not guess a fix.

## What the CI logs show

Two failed first attempts were still readable through the job API:

- Run 45075337630 attempt 1 (eng-128 branch): `RespectManual.test_not_manual_starts [manual without the option]` (the 4th subtest) failed.
- Run 45077496497 attempt 1 (eng-130 branch): the same test failed at `[no field]` (the 3rd subtest).
- Both failed with `question-bot.sh start` exiting 1 and stderr `the bot runs outside this session's view (log .../bot.log); ...`.
- Both reruns passed. A third failure on #192 (run 45047532107) was an unrelated `test_allow_coverage` failure.

## Where the message comes from

The message is printed only by `stop()` in `scripts/question-bot.sh`, called from `start()` as `stop || exit 1`. The test starts a different board in each subtest, so the board-set signature changes and `start()` stops the previous subtest's bot before launching a new one. The failure is therefore in stopping the bot of subtest N-1: after `kill -- -$pid`, `flock -n bot.lock` still reported the lock held for the full 5 s wait (50 x 0.1 s), or `bot_pid` returned nothing so no kill was sent. Subtest 1 never runs `stop()` on a live bot, which fits the failures starting at subtest 3 or 4. They could also start at 2 and have gone unseen, since the test stops at the first failed subtest.

## What I ruled out by reading

- Locks or state shared across tests: each test has its own temp state dir.
- `bot_pid` SIGPIPE under pipefail: `tr` writes the short cmdline in one write before `grep -q` can exit.
- `setsid` forking so `$!` is not the group leader: `setsid` does not fork here because a non-interactive `&` job is not a group leader. It would also fail every time, not intermittently.
- The wrapper's TERM trap: bash runs it right after the killed foreground child returns, and the signal reaches the whole group.
- The login-wait window picking up an old "logged in as" line: `from` is taken before `stop()` and the old bot logs nothing matching.

## Reproduction attempt

- 8 parallel runs of the test locally (12 cores): all passed.
- 30 parallel runs plus 24 CPU burners: all passed.
- So load alone does not reproduce it. Something specific to the CI runner is involved. Candidates I could not confirm or exclude: a signal disposition inherited from the runner's process tree, a slow fork or exec under runner I/O, or a pid-namespace or `/proc` difference.

## Recommendation (needs the owner or manager to decide)

Make the next CI failure self-explaining before attempting a fix. A narrow diagnostic ticket (Chore or Bug, standard risk) could have two parts:

1. When `stop()` fails, `scripts/question-bot.sh` also prints the recorded pid, whether `/proc/<pid>` exists, its cmdline, and which processes hold `bot.lock`, to stderr alongside the existing message.
2. In `tests/acceptance/test_question_bot_service.py`, the failing `start` call's output includes the bot log and `ps` output.

This is a diagnostic, not a fix, so I did not write it without a go-ahead. Alternative: leave the test as a known flake and rerun CI.

## Out of scope

`tests/acceptance/test_allow_coverage.py` failed once on #192 (run 45047532107) with `bash code-repo.sh: no allow.sh rule matches and the script is not exempt`. It is a separate failure and passed on rerun.

Scratch files left in /tmp (`eng147-*`) only. No checkouts or processes remain.
