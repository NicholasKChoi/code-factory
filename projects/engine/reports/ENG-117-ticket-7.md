# ENG-117 ticket 7 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-117-lock-sh-wait.md

## Summary

The ticket adds `scripts/lock.sh wait <PROJECT_DIR> <mode> [timeout]` so an interactive manage session that gets `HELD` can wait for the lock. Type Chore, component scripts, Milestone none, Risk high, about 55 LOC, no dependencies. Each attempt runs as a fresh `lock.sh acquire` child, and `wait` never holds the mutex itself. Re-spec 3 folds in the three blocking gaps from spec-gate 6:

1. **Owner answer Q129 (option A).** manage.md's wait offer is an in-session prompt (`AskUserQuestion` or chat) in every mode, whatever `questionBoard` says, and is never posted to the board.
   - The ticket states this as a deliberate exception to Question board and gives the reason: no lock is held, nothing has been read yet, and an asynchronous answer would outlive the session.
   - manage.md states the Question board exceptions in two other places: the Question board section and the Load state paragraph. Both are checked at origin/main and now must name this offer as well, so all three statements agree (Rules agree across agents invariant).
2. **Missing owner.** The shell part of `wait` checks only PROJECT_DIR, mode, and an integer timeout. Any of those missing or bad exits 2 with a `wait` usage line.
   - A missing owner is passed to the child, which prints `acquire`'s `lock.sh: no owner: ...` message and exits 2. I confirmed in `need` at origin/main that `acquire` prints the usage line only when the mode is missing.
   - On a child exit other than 0 or 3, `wait` now exits with the child's exit code.
   - The diagram no longer checks the owner in the shell. It now has a bad-argument edge and shows the child-exit passthrough.
3. **Criterion 5 (final attempt).** The test now sets the poll interval above the timeout, so the deadline attempt is the only attempt after the release. Scope 1 says the poll override accepts values larger than the timeout.

Non-blocking notes from spec-gate 6, also folded in:
- Scope 5 adds a `Popen`-based waiter helper to `LockCase`, which streams stderr and always stops the waiter in cleanup.
- `scripts/allow.sh` is listed as out of scope because it already allows `lock.sh *`.
- The guide.md sentence for Scope 3 says what `wait` does. The `--force` takeover sentence is left as is.

Changed criteria are tagged `(respec 3)`: 5, 9, 13. Scope items 1 (argument checks, output, poll override), 2, and 5 are also tagged.

## Diagrams

One flowchart of the `wait` decision path. It now includes the bad-argument exit and the child-exit-code passthrough, and no longer has the shell owner check.

## Lint

`ticket-lint.py --graph ... --spec <code repo> origin/main <ticket>` exited 0 with no output. The ticket is `high` risk, so spec-gate runs its own checklist and I did not do the low-risk self-check.

## Open questions

none (Q129 is answered and folded into Context and Scope 2)

## Overlap

ENG-116 also edits `CHANGELOG.md` `## Unreleased`. Scope 4 already tells the implementer to add the bullet without depending on ENG-116. No other overlap.

## Branch work

None. The ticket has not been started.
