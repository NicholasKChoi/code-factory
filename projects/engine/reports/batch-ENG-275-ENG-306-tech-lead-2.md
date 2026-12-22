# Tech-lead report: batch ENG-275 to ENG-306

Decision: no blockers, no untested hotspots. Two draft PRs opened, both against `main` (independent, not stacked; neither branch contains the other).

## PRs
- https://github.com/NicholasKChoi/code-factory/pull/380 (base main), new, head 196bb49fa73c1f2073d4bd3c99bacff43490a79e
  - Merge risk: **medium** - public script name changes and the script gates auto-merge's CI wait, but it stays behavior-compatible and a revert restores the `.sh`.
  - Review focus: No hotspots: a line-for-line port whose exit-code table is pinned by the acceptance and model tests.
- https://github.com/NicholasKChoi/code-factory/pull/381 (base main), new, head 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9
  - Merge risk: **medium** - a public script name and call shape change across prompts, and `record` and `handoff` write state files; both stay backward-compatible and a revert restores the `.sh`.
  - Review focus: No hotspots: a mechanical port whose behavior the existing acceptance cases and the new model test pin.

## Reviewed
`origin/main` (5defc1a)...each branch. ENG-275: 14 files, +639/-198. ENG-306: 13 files, +1061/-199. Read ci-wait.py, checks-evidence.sh, run-pass.py hunks, retro-gather.py (docs, record, collectors); grepped both branches for leftover `ci-wait.sh` and `retro-gather.sh` references (only the model JSON origin fields and a test that asserts the old file is gone). The suite report passed at both tips.

## Notes (non-blocking)
- Existing users' allow rules for the `.sh` forms go stale; `allow.py` writes the `.py` rule always, so re-running it fixes that.
- Whether the real `gh` behaves as the fake `gh` assumes is an unverified assumption in the tickets; no preview deploy applies, so no Preview checks section was written.

## Verdict
verdict: OPENED
pr: ENG-275 380 196bb49fa73c1f2073d4bd3c99bacff43490a79e new
pr: ENG-306 381 360f93fb59fc3bc0fdc097535f2b3a99c22d67d9 new
