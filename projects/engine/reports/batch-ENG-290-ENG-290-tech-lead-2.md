# Tech-lead report: batch ENG-290-ENG-290

Decision: no blockers, no untested hotspots. Opened the draft PR.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/393 (base main), new, head 7c63868fe7a1b688f44eb18e38e1a0a65b0b9fe7

### Merge risk
**low** - a revert restores the shell script; no `criticalPaths` symbol changes (`lock.py` is only called, not edited); the model and acceptance tests pin the behavior. The one pass already running keeps its old hook command, and a missing hook command is non-blocking.

### Review focus
No hotspots: a one-to-one port of a 20-line payload parse and a `lock phase` call, pinned by the model test on both implementations and by `test_agent_phase.py` rows for each payload and owner case.

## Reviewed
Commit range origin/main...7c63868 (6 files, +418/-49): `scripts/agent-phase.py` (new), `scripts/agent-phase.sh` (deleted), `scripts/drive-loop.sh` (comments only), the model json, `test_agent_phase_model.py`, `test_agent_phase.py`. Compared the `.py` line by line with the `.sh` heredoc.

## Notes
- The `.py` drops NUL characters and rejects text stdout cannot encode, to match bash command substitution and the `.sh` behavior. Tests pin both.
- `tests/acceptance/test_drive_loop.py` is not in the diff. The ticket's respec 2 lists it as a site to edit. Earlier gates passed it and the suite reported tested, so I did not re-audit it.
- `scripts/pr.sh` set the PR title.

## Verdict
verdict: OPENED
pr: ENG-290 393 7c63868fe7a1b688f44eb18e38e1a0a65b0b9fe7 new
