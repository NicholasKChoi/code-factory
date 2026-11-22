# ENG-117 re-spec 4 (ticket author report)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-117-lock-sh-wait.md

## Summary
Folded owner answer Q130 (supersedes Q129) into Scope and criteria. The `wait` subcommand becomes
`lock.sh acquire <PROJECT_DIR> <mode> --wait [timeout]`. The script decides: it waits only when
CODE_FACTORY_DRIVE_PASS is unset and the live holder's kind is `drive`; under a drive pass, or against an
interactive holder, it returns HELD at once as `acquire` does. While waiting it keeps a yield request in the
state dir (refreshed per attempt, lease-based liveness, removed on every exit path, name outside the
`manager-*.json` glob), checked through a new `lock.sh` subcommand. `drive-loop.sh` checks it before each pass,
ends after the current pass with its existing release, exits 0, and does not re-exec from a queued rerun.
manage.md Manager lock says only: acquire with `--wait` in the background, continue on ACQUIRED; the offer,
timeout text, and both Question board exceptions are removed. guide.md, CHANGELOG, tests updated in Scope.
Risk stays high. Open questions: none. LOC estimate 130. Diagrams: two Mermaid flowcharts (wait decision,
drive-loop read/act/record with the yield edge).

## Files named in Scope
scripts/lock.sh, scripts/drive-loop.sh, commands/manage.md (Manager lock; Question board and owner-questions
paragraph restored to base; Fresh-session loop gains the yield stop), docs/guide.md, CHANGELOG.md,
tests/acceptance/test_lock.py, tests/acceptance/test_drive_loop.py, tests/acceptance/fixture.py (poll var stays).

## Re-spec section
Added `## Re-spec 4`. Branch work that stands: shell retry loop, argument checks, poll override, fixture entry,
LockWaitTest structure (renamed to `--wait`). Replaced: manage.md offer and exception text, `wait` wording in
guide and CHANGELOG.

## Lint
`ticket-lint.py` with --graph and --spec: no errors or warnings printed.

## Notes for the manager
- Ticket stays Type Chore as assigned; the loop now ends on a yield, which the owner can see. Retype if you prefer.
- Values left to the implementer: yield file name and check subcommand name, default timeout, progress interval, poll var (already `CODE_FACTORY_LOCK_POLL`).
- No overlap with other tickets found; no docs item proposed (not a Bug).
