# Tech-lead report: batch ENG-325-ENG-325

## Decision

OPENED. No blockers and no untested hotspots.

## Opened

- https://github.com/NicholasKChoi/code-factory/pull/433 (draft), base `main`, new, head `938a4731408242cbe777433726269451d97a269b`

The branch was already on origin at that SHA, so the push reported `Everything up-to-date`. CI on the PR was not checked.

## Merge risk
**low** - a revert fully undoes it, no public surface or critical path is touched, and tests pin the changed behavior.

## Review focus
No hotspots: the change is confined to reading one line of a usage-limit message and to clamping a sleep. The forms read before are compared against `date -d` waits in the tests, unreadable text keeps the old fallback, and every wait stays capped.

## What I reviewed

- Range `d85820c..938a473` (2 commits).
- `scripts/drive-loop.py` +47/-16; `tests/acceptance/test_drive_loop_port.py` +104/-5.
- Context read: `limit_reset`, `reset_wait`, the usage-limit path in `one_pass`, `reset_epoch` in `scripts/run-pass.py`.
- Test results are taken from the earlier gates' reports; I ran no tests.
- Stack check: one member on `main`; its diff holds only its own two commits.

## Non-blocking notes

- `scripts/drive-loop.py:246-248`: a reset still past after the one-day roll now sleeps 0, so the pass is redone at once, at most 3 times. It takes a text such as `yesterday 3pm` or a past date; I found no producer that prints one. Pinned by `test_a_reset_more_than_a_day_past_sleeps_zero`.
- `scripts/drive-loop.py:500-505`: `15 Dec 21 UTC` reads as 15:00 on Dec 21, while the implementer reports `date -d` takes 21 as the year. The form without a zone does the same at the base. No producer found.
- The ticket's assumption that `date -d` reads the ten zone names as fixed offsets is reported by the implementer as false on hosts whose own zone uses the abbreviation. The code uses fixed offsets as the ticket's scope says. The PR's Preview check states this. I confirmed only the `TZ=UTC` readings (`3pm CST` gives 21:00, `3pm CET` gives 14:00).
- The TASK-GRAPH row for ENG-325 has `dependsOn=ENG-310,ENG-317,ENG-320`, while the ticket says `Depends on: none` (re-spec 1). All three are integrated, so the base and stack are unaffected.

## Commands that failed or needed a workaround

- No command failed, was denied, or was blocked.
- I wrote a one-character placeholder file by mistake at `/home/user/code-factory/.claude/code-factory/worktrees/tech-lead-ENG-325-body.md` (outside my scratch) and removed it with `rm`. The PR body file is in the scratchpad.

## Verdict

verdict: OPENED
pr: ENG-325 433 938a4731408242cbe777433726269451d97a269b new
