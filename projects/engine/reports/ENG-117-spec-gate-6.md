# ENG-117 spec gate 6

**Verdict: NEEDS_SPEC**

ticket-lint printed no errors or warnings. I read `origin/main` for `scripts/lock.sh`, `commands/manage.md`, `docs/guide.md`, `tests/acceptance/test_lock.py`, `fixture.py` and `scripts/allow.sh`.

The gaps from gate 4 are closed:
- The sleep is `min(poll interval, time remaining)`.
- A final attempt is made at the deadline.
- Each attempt is a fresh `lock.sh acquire` child.
- The decision is on the child's exit code.
- Timeouts are integer seconds.
- Child stderr passes through.
- Both adjacent invariants are named.
- Every high-risk hotspot has a failing-test criterion: takeover of a live holder, `ACQUIRED` only on exit 0, a mutex held across the sleep, a stale lease clock, a missing final attempt, and a non-0/3 child exit.
- The mutex-as-directory setup fails the child with exit 1 (I ran it). `wait`'s shell never opens the mutex, so the setup holds.

## Gaps

1. **Scope 2 / manage.md offer - undefined board flow, contradicts the lock rule (main path).**
   - Scope says the wait offer "follows Question board: a board post when `questionBoard` is true, except `retro`", and also "No lock is held at that point".
   - Question board writes `QUESTIONS.md` and starts the bot, and manage.md says every mode takes the lock before it reads or writes anything else. The `questionBoard` flag lives in `PROJECT.md`, which the session has not read yet.
   - A board item is answered asynchronously, possibly hours later. The ticket does not say what the session does after posting. Its options are to stop, or to block on the board.
   - Nothing says which later session or step runs `wait` once the answer arrives. That step is the point of the feature.
   - The implementer would have to invent this.
   - **Fix**: make the wait offer an in-session prompt (`AskUserQuestion` or chat) in every mode, regardless of `questionBoard`. It is a transient question about this live session that cannot outlive it. State that this is a deliberate exception to Question board, and that nothing is read or written before the lock. Alternatively, define the board round trip fully: item shape, `blocks=`, and which step runs `wait` on the answer. The in-session prompt is far smaller.
   - Any owner decision on the exception is `owner`.

2. **Scope 1, Output and exit codes - the quoted behavior does not match `acquire`.**
   - The ticket says "A missing owner or missing `<mode>` exits 2 with the usage line, as `acquire` does".
   - At the base, a missing owner prints `lock.sh: no owner: CLAUDE_CODE_SESSION_ID is unset; run it from a Claude Code session`. Only a missing mode prints `usage: lock.sh ...`.
   - The diagram and Scope also say `wait` validates the owner in the shell before the mutex. The child's own check would produce exit 2 anyway.
   - **Fix**: say "a missing owner exits 2 with `acquire`'s no-owner message (the child's, passed through), a missing mode or a bad timeout exits 2 with the `wait` usage line". Drop owner validation from the diagram's first box, or say it is the same message.

3. **Acceptance criterion 5 (final attempt) - the test's route to a pass is unstated.**
   - With integer-second timeouts and a poll interval override, the test needs a poll interval larger than the remaining time. For example, timeout 1 and poll 5 sleeps 1 second. The holder releases during the sleep, and the final attempt must acquire.
   - The criterion should say the poll interval override must accept a value larger than the timeout, and the test uses it. Otherwise a waiter with poll below the timeout reaches the same result through an ordinary retry, and the test cannot fail.
   - **Fix**: add "the test sets the poll interval above the timeout so the only attempt after the release is the deadline attempt".

## Notes (non-blocking)

- The tests need a concurrent waiter. `fixture.py`'s `run` is a blocking `subprocess.run`, so the implementer adds a `Popen` helper to `LockCase`. Scope 5's "on the existing helpers" slightly understates this.
- `scripts/allow.sh` already allows `lock.sh *`, so `wait` needs no allow change.
- `docs/guide.md` lines 294-295 list the subcommands, and the Scope 3 fix covers them. The `docs/guide.md` text at line 301 about taking over with `--force` could mention waiting as an alternative. This is optional.
