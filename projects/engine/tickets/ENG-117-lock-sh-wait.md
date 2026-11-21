# ENG-117: Add `lock.sh wait` so an interactive mode can wait for a held manager lock

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents (its `commands/**` path matches: manage.md Manager lock changes how `HELD` is handled, and the two manage.md statements of the Question board exceptions must agree with it); Merging stays gated (`scripts/**` and `commands/manage.md` match; `wait` adds no `gh pr` step); Plugin paths stay portable (`commands/**` matches: the new manage.md example calls the script through `$L`)
- **Unverified assumptions**: `flock` on the `manager.mutex` fd is released when the holding `lock.sh` process exits, so a waiter that runs each attempt as a separate `lock.sh acquire` process never holds the mutex between attempts (tests exercise this with real `flock`, so it is verified, not faked)
- **LOC estimate**: 55 (scripts/lock.sh: new `wait` branch before the mutex is taken, header, usage line; commands/manage.md and docs/guide.md prose)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Add a lock-wait script (or `scripts/lock.sh wait <PROJECT_DIR> [timeout]`)" (owner via session, 2026-11-21)

## Context

An interactive mode (for example `retro`) that gets `HELD` from a running drive can today only stop or, when the owner says the holder is gone, `--force`. The owner wants it to be able to wait for the drive to finish and then take the lock. `scripts/lock.sh` is a `criticalPaths` file (`why`: a defect runs two managers on one project or blocks all), so the wait must never take a lock a live holder still has, must never report `ACQUIRED` unless its own acquire wrote the lock, and must never hold the serialization mutex while it sleeps.

At the base, `acquire`'s argument checks live in the `need` helper of the `python3` body: a missing `<mode>` prints the `usage: lock.sh ...` line and exits 2; with the mode given but no owner (`CODE_FACTORY_LOCK_OWNER` and `CLAUDE_CODE_SESSION_ID` both unset) it prints the `lock.sh: no owner: ...` message, not the usage line, and exits 2.

The owner decided (Q129, option A) that the offer to wait is an in-session prompt in every mode, never a board item: no lock is held when it is asked, the session has read nothing yet (so not `PROJECT.md` `questionBoard`), and a board answer arrives asynchronously after the session that could act on it is gone.

## Scope

Behavior change is additive: no existing subcommand's output, exit code, or lock file format changes.

1. `scripts/lock.sh`: add `wait <PROJECT_DIR> <mode> [timeout-seconds]`. It behaves as `acquire` (same owner rules, same lock file written, no `--force`), except that on a live other holder it retries until the holder releases or its lease lapses, then acquires. Examples of where to look: the `acquire` branch and the `need` helper of the `python3` body, the top-level `exec 8>` and `flock 8` that today wrap the whole script, `drive-loop.sh`'s own release and lease renewer.
   - Structure: today the mutex is taken at the top level before the `python3` body, so every subcommand runs inside it. `wait` branches off in the shell before `exec 8>` / `flock 8` and never takes the mutex itself. Each attempt is a separate `lock.sh acquire <PROJECT_DIR> <mode>` child process with the same environment (so the same owner and kind rules), which takes and drops the mutex and computes its own lease clock and repo; never an in-process loop inside the `python3` body (its `epoch` is fixed per process, so the lapse case would never fire). The sleep between attempts holds nothing and is `min(poll interval, time remaining)`, so the final attempt lands at the deadline, not after it, and a waiting `wait` must not keep another `lock.sh` call (`status`, `phase`, `renew`, `release`, another owner's `acquire`) from running.
   - Decision per attempt, on the child's exit code, not its output: 0 means acquired; 3 means held, retry; any other exit stops the wait at once (no retry until the timeout) and `wait` exits with the child's exit code, the child's error output reaching the caller, and no `ACQUIRED` printed. The child's stderr (for example a lease-lapse warning) passes through to the caller on a successful wait as well.
   - Argument checks in the shell, before any child runs: a missing `<PROJECT_DIR>` or `<mode>`, or a timeout that is not a non-negative integer number of seconds (a decimal such as `1.5`, a non-numeric value, a negative number), exits 2 with a usage line for `wait`. `wait` does not check the owner itself: a missing owner reaches the first child, which prints `acquire`'s no-owner message and exits 2, and `wait` passes that through by the rule above. (respec 3)
   - Timeout: when the deadline is reached, `wait` makes one final attempt before giving up, so a timeout of 0 makes exactly one attempt.
   - Output and exit codes: `ACQUIRED` and exit 0 on success (the same line `acquire` prints). On timeout, print the last `HELD <holder summary>` line to stdout and exit 3, the same as an `acquire` refusal. (respec 3)
   - Print one line to stderr when the first attempt is refused, naming the holder, so a session shows why it is blocked; the retries print nothing more.
   - A default timeout when the argument is omitted: pick a value below the 10 minute foreground Bash limit (common.md, Processes) and state it in the header. A poll interval with an environment override (next to `CODE_FACTORY_LOCK_LEASE`) so tests need not sleep for real seconds; the implementer names it and documents it in the header. The override accepts a value larger than the timeout (the sleep is then the time remaining). (respec 3)
   - Update the header usage block and the final `usage:` line of the `python3` body to list `wait`.
2. `commands/manage.md` Manager lock: on `HELD`, an interactive session offers the owner a choice to wait besides stopping and `--force`, and acts on `ACQUIRED` as for `acquire`. (respec 3)
   - The offer is an in-session prompt (`AskUserQuestion` or chat) in every mode, whatever `questionBoard` says, and never a board item. The text states this is a deliberate exception to Question board and why: no lock is held, nothing has been read or written yet, and an asynchronous board answer would outlive the session that could act on it.
   - The two places manage.md states the Question board exceptions (the Question board section, which today names only `retro`, and the Load state paragraph that says every owner question but `retro`'s goes on the board) name this offer as an exception too, so the three statements agree.
   - The example calls the script through the existing `$L` variable (`$L wait $PROJECT_DIR <mode>`), never an absolute path. The text says which timeout the session passes (the script's default or a stated value) and that the Bash call's own timeout is set above it.
   - A `wait` that times out stops as `HELD` does; any other non-zero exit is reported with the script's error and the session stops. Under `claude -p` there is no owner to offer it to: it still ends with `blocked: manager lock held`.
3. `docs/guide.md` "Manager locks and the footer label": the subcommand list no longer matches the script's; add `wait` and say in one sentence what it does (an interactive run on a held lock can wait for it instead of stopping). The `--force` takeover sentence stays true. `README.md` has no `lock.sh` mention at the base.
4. `CHANGELOG.md` `## Unreleased`: one entry for `lock.sh wait` (ENG-116 also edits this section; add your bullet without depending on it).
5. `tests/acceptance/test_lock.py`: new cases (see Acceptance criteria). `LockCase`'s helpers run `lock.sh` through a blocking `subprocess.run`, so add a helper to `LockCase` that starts `lock.sh wait` as a background `subprocess.Popen` with the same environment, lets the test read its stderr line by line, and always stops the process in cleanup. Existing tests keep their assertions; the `LockExitCodeTest.test_exit_codes` table gets rows for the new argument errors. (respec 3)

**Out of scope:** `drive-loop.sh`, `control.py`, or any other caller using `wait`; changing `acquire`'s `HELD` handling or its argument messages; a wait for `--force`; changing lease length or the hooks module's renewer; a `REPO.md` field (no migration needed); `scripts/allow.sh` (it already allows `lock.sh *`).

## Diagrams

```mermaid
flowchart TD
  A["wait: check PROJECT_DIR, mode, integer timeout in the shell (no mutex; owner left to the child)"] -->|bad argument| U["wait usage line, exit 2"]
  A --> B["child process: lock.sh acquire (takes and drops mutex)"]
  B -->|exit 0| C["print ACQUIRED, exit 0"]
  B -->|exit 3 HELD| D{"deadline reached?"}
  B -->|"other exit (e.g. 2 no owner, 1 mutex error)"| G["pass child error through, exit with the child's code, no retry"]
  D -->|no| E["sleep min(poll, time remaining), no mutex held"]
  E --> B
  D -->|"yes (that attempt was the final one)"| F["print last HELD line, exit 3"]
```

## Acceptance criteria

- [ ] With another owner's live lock, `wait` with a short timeout exits 3 and prints a line starting `HELD ` naming that holder, and the holder's lock file is unchanged; a test fails if `wait` takes the lock over a live holder (the `--force` behavior).
- [ ] A `wait` started while another owner holds a live lock exits 0 with `ACQUIRED` after the holder releases mid-wait, and the lock file then names the waiter as owner with the requested mode. The test synchronizes on the waiter's first-refusal stderr line (not on a sleep), releases the holder only after reading it, and asserts the waiter had not yet acquired at that point. (respec 1)
- [ ] A `wait` started against a lock whose lease then lapses mid-wait acquires once it lapses (lapse the lock file after the waiter's first-refusal stderr line is read); a test fails if the attempts share one lease clock instead of each running as a fresh process. (respec 1)
- [ ] With no existing lock, `wait` acquires on the first attempt and exits 0; a timeout of 0 against a live holder makes one attempt and exits 3. (respec 1)
- [ ] A holder that releases between the last sleep and the deadline is still acquired. The test sets the poll interval above the timeout, so the only attempt after the release is the deadline attempt, and releases the holder after the first-refusal stderr line; it fails if `wait` gives up at the deadline without a final attempt. (respec 3)
- [ ] While a `wait` is blocked on a live holder, a `status` call and a `phase` call by the holder finish while the waiter is still blocked (the waiter has not exited when they return); a test fails if the wait holds the mutex across its sleep. (respec 2)
- [ ] A child `acquire` exit other than 0 or 3 (for example `manager.mutex` made a directory, which fails the child's own mutex open but not `wait`'s shell, since `wait` never opens it) makes `wait` exit non-zero and not 3, without printing `ACQUIRED` and without retrying until the timeout; a test fails if `wait` treats that exit as success or as `HELD`. (respec 1, respec 2)
- [ ] A waiter that already holds the lock (same owner) gets `ACQUIRED` at once with the mode updated, as `acquire` does.
- [ ] `wait` with a mode but no owner exits 2 and its stderr carries the same no-owner message `acquire` prints in that case; `wait` without `<mode>`, with a non-numeric timeout, with a decimal timeout, and with a negative timeout each exit 2 with a usage line naming `wait`; rows are added to the exit-code table in `test_lock.py`. (respec 3)
- [ ] `wait` under `CODE_FACTORY_DRIVE_PASS=1` and with a drive owner (`CODE_FACTORY_LOCK_OWNER`) writes a `drive` kind lock the same way `acquire` does (owner and kind taken from the same rules); one test covers the drive owner.
- [ ] Every pre-existing `test_lock.py` and `test_drive_loop.py` case keeps its assertions and passes; `acquire`, `phase`, `release`, `status`, `renew`, `end` output and exit codes are unchanged.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/lock.sh`.
- [ ] manage.md Manager lock describes the wait choice on an interactive `HELD` as an in-session prompt in every mode, states it is a deliberate exception to Question board with the reason, and manage.md's other statements of the Question board exceptions name it too; the example goes through `$L` with no absolute path, names the timeout the session passes and the Bash call timeout above it, and leaves the `claude -p` stop unchanged. The docs-prose check is review's reading of the file (no test asserts prompt wording). (respec 3)
- [ ] No README or `docs/guide.md` subcommand list for `lock.sh` omits `wait`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: how each wait attempt runs given the top-level mutex (stale `epoch` risk), whether a final attempt is made at the deadline, decimal timeouts, a child exit other than 0 or 3 (untested hotspot), test synchronization, and two adjacent invariants.
- Changed: each attempt is a fresh `lock.sh acquire` child decided on its exit code; a final attempt at the deadline; integer seconds only; a non-0/3 child exit stops the wait non-zero without `ACQUIRED`; manage.md names the timeout and uses `$L`; Invariants adds "Merging stays gated" and "Plugin paths stay portable"; criteria tagged `(respec 1)`.
- Branch work: none exists yet (ticket not started).

## Re-spec 2 - 2026-11-21

- Underspecified: how the wait offer asks (retro asks in session, others use the board, no lock held), the sleep before the final attempt, what "responsive" means for status and phase, child stderr on success, and a child-error setup that fails the child but not `wait`'s shell.
- Changed: manage.md offer follows Question board; sleep is `min(poll interval, time remaining)`; status/phase criterion is "finish while the waiter is blocked"; child stderr passes through; child-error example is `manager.mutex` as a directory.
- Branch work: none exists yet (ticket not started).

## Re-spec 3 - 2026-11-21

- Underspecified: the board flow for the wait offer (no lock held, asynchronous answer, `questionBoard` unread); the missing-owner message, which `acquire` prints as its no-owner message rather than the usage line; and how the final-attempt test can fail.
- Changed: per the owner's answer (Q129, A) the offer is an in-session prompt in every mode, stated as a Question board exception in all three manage.md places; `wait` checks only path, mode, and timeout in the shell and passes the child's exit code and no-owner message through (diagram's owner check dropped); the final-attempt test sets poll above the timeout; Scope 5 adds a `Popen` helper to `LockCase`.
- Branch work: none exists yet (ticket not started).
