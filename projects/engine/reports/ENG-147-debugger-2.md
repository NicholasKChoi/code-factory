# ENG-147 debugger pass 1 (report 2)

## Step taken

1. Read `scripts/question-bot.sh`, `tests/acceptance/test_question_bot_service.py`, `test_question_bot_stale.py`, and `fixture.py` at origin/main (be6567d), in scratch `debug-ENG-147`.
2. Pulled the failing CI log (run 45075337630 attempt 1). It shows only the assertion message. Checked that the failing SHAs (1564d3f, 177f350) have the same script and tests as main.
3. Local stress: 20 parallel runs pinned to one CPU. All passed.
4. Diagnostic branch `debug/ENG-147` (caeaa0a), pushed with push.sh. No PR.
   - `stop()` logs, on failure only, with the prefix `[debug ENG-147]`: the recorded pid, the bot_pid result (whether /proc exists, the cmdline length, and the PIPESTATUS of a re-run), the pgid and sid, the kill result, the lock holders (pid, fd, and /proc stat fields), and the last lines of the bot log.
   - `.github/workflows/debug-bot-stop.yml` runs on `push: debug/**` (main's ci.yml does not run on branch pushes). It runs 4 shards x 25 loops of the two bot test modules.
5. Diagnostic run: https://github.com/NicholasKChoi/code-factory/actions/runs/45088916511.

## Result

3 failures in 100 loops: 2 in `StaleBotCase.test_restarts_after_bot_change` and 1 in `RespectManual.test_not_manual_starts [no field]`. All 3 show the same state.

- The recorded pid is the live lock holder: the setsid wrapper `bash` (ppid 1, pgid = sid = pid) and its child `sleep`, in the same group.
- `bot_pid=fail`, so `kill=none`: no signal was sent, and the lock stayed held for the full 5 s.
- In one failure, the immediate re-run of bot_pid's `tr '\0' ' ' < /proc/<pid>/cmdline | grep -q 'bot/run.py'` returned PIPESTATUS `141 0`: tr was killed by SIGPIPE after grep matched. In the other two, the re-run gave `0 0`, so the failure was transient.

Locally, 3000 runs of the same pipeline all returned `0 0`.

## Cause (confirmed)

`scripts/question-bot.sh:bot_pid` runs `tr ... | grep -q 'bot/run.py'` under `set -o pipefail`. When `grep -q` exits on its match before `tr` finishes writing, `tr` dies of SIGPIPE (141). The pipeline then fails, and `bot_pid` rejects the live bot. `stop()` sends no kill, waits 5 s on the still-held lock, and prints "the bot runs outside this session's view".

The ticket author ruled SIGPIPE out by assuming tr makes a single write. That assumption fails on the CI runner. Why tr writes late there is unknown, and the fix does not depend on it.

## Fix direction

- Drop the pipeline: `grep -qaF 'bot/run.py' "/proc/$pid/cmdline"`, or read the cmdline into a variable and test it with `[[ ]]`.
- Check `scripts/` for other `| grep -q` guards under pipefail.
- Impact beyond tests: `status`, and real `start`/`stop`, can falsely report a foreign bot or a `?` pid.

## RCA diff

- Status: investigating -> confirmed.
- Passes: 0 -> 1.
- Debug branch: debug/ENG-147 at caeaa0a, plus the run URL.
- Evidence: added the code-drift check, the CI trigger fact, the local stress, the diagnostic run findings, and the local pipeline count.
- Hypotheses: replaced with the confirmed SIGPIPE hypothesis.
- Ruled out: added code drift, a wrong pid, setsid not making a group leader, a holder outside the group, slow death, and a cmdline mismatch.
- Filled Cause, Why it escaped, and Fix direction. Added a Pass log line.

## Cleanup

- Scratch `debug-ENG-147` removed.
- Task checkout `worktrees/debug/ENG-147` and branch `debug/ENG-147` kept. The branch carries its own workflow, so delete it once the fix ticket exists.
- No processes left running. One `mktemp -d` dir under /tmp from the forced-failure check remains; it is harmless.

## Out of scope

`test_allow_coverage` failure on run 45047532107 (`bash code-repo.sh: no allow.sh rule matches and the script is not exempt`) is unrelated; not investigated.

## Verdict

**CONFIRMED.** No failing unit test was written. The confirming evidence is the CI diagnostic log line `pipe=141 0` on branch debug/ENG-147 (run 45088916511).
