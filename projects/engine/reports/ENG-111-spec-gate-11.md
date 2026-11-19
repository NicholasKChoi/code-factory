# ENG-111 spec-gate 11

**Verdict**: READY

ticket-lint on origin/main: no errors, no warnings.

## CHANGELOG check (the requested item)

- On branch `eng-111-board-lock-state-dir` (HEAD 1eb1e5d), `CHANGELOG.md` `## Unreleased` still holds the entry Scope names for deletion. It reads "`control.py file` with `driveOnAnswer: true` now exits 1 naming the step (`create state dir for drive request`) when the per-user state dir cannot be created, instead of printing a traceback." It is at lines 16-17 and is identical on origin/main (line 9).
- The text matches the Scope description, so the deletion target is unambiguous: delete that one two-line bullet, no rewording.
- The branch's own new entry (lines 5-10) already says `control.py file` with an unusable state dir exits 1 at `append to BACKLOG.md` without filing, so it agrees with the deletion.
- Claim check in `scripts/control.py` at the branch: `drive` raises `Failed("lock.sh status", ...)` (lines 75-82) before `write_request` creates the state dir (line 90, step "create state dir for drive request"). `file_item` reports `append to BACKLOG.md` (line 143). Re-spec 3's reasoning holds, so no command reaches the deleted entry's step when the state dir cannot be created.
- The deletion is not yet on the branch. Re-spec 3 says that is the only remaining work.

## Other items

All 16 checks pass.

- Scope, criteria, Risk (high), Unverified assumptions and docs are consistent.
- The high-risk hotspots each have a failing-test criterion: the no-fallback and no-unlocked-write failure path, the cross-TMPDIR lock, and the unset or empty `XDG_STATE_HOME` default.

## Notes

- After the deletion, check blank-line spacing in Unreleased so the two neighboring bullets stay separated as the file's style has them.
