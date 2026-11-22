# ENG-117: Add `lock.sh acquire --wait` so an interactive session can wait for a running drive to hand over the manager lock

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents (its `commands/**` path matches: manage.md Manager lock changes how `HELD` is handled and `drive-loop.sh`'s stop conditions change, and manage.md's drive-loop section must agree with the script); Merging stays gated (`scripts/**` and `commands/manage.md` match; the wait adds no `gh pr` step); Plugin paths stay portable (`commands/**` matches: the manage.md example calls the script through `$L`)
- **Unverified assumptions**: `flock` on the `manager.mutex` fd is released when the holding `lock.sh` process exits, so a waiter that runs each attempt as a separate `lock.sh acquire` process never holds the mutex between attempts (tests exercise this with real `flock`, so it is verified, not faked)
- **LOC estimate**: 140 (scripts/lock.sh: the `--wait` branch before the mutex is taken, the yield request and its liveness check, header, usage; scripts/drive-loop.sh: the between-pass check; commands/manage.md, docs/guide.md prose)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Add a lock-wait script (or `scripts/lock.sh wait <PROJECT_DIR> [timeout]`)" (owner via session, 2026-11-21); owner answer Q130

## Context

An interactive session (for example `retro`) that gets `HELD` from a running drive can today only stop or, when the owner says the holder is gone, `--force`. The owner wants the session to wait for the drive to finish and take the lock, with no question asked: the script decides. `scripts/lock.sh` is a `criticalPaths` file (`why`: a defect runs two managers on one project or blocks all), so the wait must never take a lock a live holder still has, must never report `ACQUIRED` unless its own acquire wrote the lock, and must never hold the serialization mutex while it sleeps.

At the base, `acquire`'s argument checks live in the `need` helper of the `python3` body: a missing `<mode>` prints the `usage: lock.sh ...` line and exits 2; with the mode given but no owner (`CODE_FACTORY_LOCK_OWNER` and `CLAUDE_CODE_SESSION_ID` both unset) it prints the `lock.sh: no owner: ...` message, not the usage line, and exits 2. A drive pass runs with `CODE_FACTORY_DRIVE_PASS=1` (`drive-loop.sh`); an interactive session does not have it set. `drive-loop.sh` takes the lock for the whole loop under `CODE_FACTORY_LOCK_OWNER`, which makes the lock's `kind` `drive`, and only releases it when the loop ends.

The owner decided (Q130, which supersedes Q129) that no owner question exists at all, so there is no Question board exception: `lock.sh` decides whether to wait, and a waiter asks the running drive loop to end after its current pass.

## Scope

Behavior change is additive: no existing subcommand's output, exit code, or lock file format changes, and `acquire` without `--wait` is unchanged. The implementation already on the branch has a separate `wait` subcommand and a manage.md owner offer; this rework replaces both (see Branch state below).

1. `scripts/lock.sh`: `acquire <PROJECT_DIR> <mode> --wait [timeout-seconds]` (the flag may sit beside `--force` in the existing flag position; `--wait` with `--force` exits 2 with a usage line, since a wait for a takeover has no meaning). Drop the `wait` subcommand and its usage mention. Examples of where to look: the `acquire` branch and the `need` helper of the `python3` body, the top-level `exec 8>` and `flock 8` that today wrap the whole script, the existing `wait` branch in the shell before `exec 8>` (reuse its loop, argument checks, and poll override).
   - Decision in the script, per attempt, on the child's exit code and the holder's recorded `kind`: the script waits only when the caller is an interactive session (`CODE_FACTORY_DRIVE_PASS` unset) and the live holder's kind is `drive`. The shell reads the kind from the child's `HELD` stdout line, as the first word after `HELD ` (the holder summary begins with the kind, as in `HELD drive manager (owner ...)`); any other first word, including a lock with no recorded kind, counts as not `drive`. (respec 5) Under a drive pass (`CODE_FACTORY_DRIVE_PASS=1`, which is `claude -p`), or when the holder is an interactive manager, `--wait` behaves as `acquire` does: `HELD <holder summary>` on stdout, exit 3, at once, no retry, no progress line, no yield request.
   - Structure: `--wait` branches off in the shell before `exec 8>` / `flock 8` and never takes the mutex itself. Each attempt is a separate `lock.sh acquire <PROJECT_DIR> <mode>` child process with the same environment (so the same owner and kind rules), which takes and drops the mutex and computes its own lease clock and repo; never an in-process loop inside the `python3` body (its `epoch` is fixed per process, so the lapse case would never fire). The sleep between attempts holds nothing and is the smallest of the poll interval, the time remaining, and half of `CODE_FACTORY_LOCK_LEASE` (as the waiter's environment sets it, default 60), so the final attempt lands at the deadline, not after it, the yield request is refreshed well within the lease whatever the poll override says, and a waiting `acquire --wait` must not keep another `lock.sh` call (`status`, `phase`, `renew`, `release`, another owner's `acquire`) from running. (respec 5) The wait's clock must run under bash 4 as well as bash 5: the branch's loop reads bash 5's `EPOCHREALTIME`, which is unset under bash 4 and makes the script exit 1 under `set -u`; `drive-loop.sh` already depends on GNU `date`. (respec 5)
   - Decision per attempt: child exit 0 means acquired (print `ACQUIRED`, exit 0); 3 means held (wait or stop as above); any other exit stops at once (no retry until the timeout) with the child's exit code, the child's error output reaching the caller, and no `ACQUIRED` printed. The child's stderr (for example a lease-lapse warning) passes through on a successful wait as well.
   - Yield request: while it waits on a drive holder, the waiter leaves a yield request for that project, which `drive-loop.sh` checks between passes. The request is the file `drive-<hash>.yield` in the state dir (`${XDG_STATE_HOME:-~/.local/state}/code-factory`), where `<hash>` is the same 16-hex project key the lock file `manager-<hash>.json` (`path_for` in `lock.sh`) and `drive-loop.sh`'s `drive-<key>.*` files use (the first 16 hex digits of the SHA-1 of the project's real path); the name sits outside the `manager-*.json` glob that `status` and `all_paths` scan. Its freshness is the file's mtime: the waiter writes it no later than the first refusal and updates its mtime on every attempt; it is removed when the waiter exits for any reason (acquired, timeout, a non-0/3 child exit, a signal). Its liveness follows the lock's lease rule: a request whose mtime is `CODE_FACTORY_LOCK_LEASE` seconds or more in the past counts as absent, so a waiter that was killed never makes a later loop end early, and a test ages a request by setting its mtime (`os.utime`). Two waiters on one project share the file; the first to exit removes it until the other's next refresh, and the header says so. (respec 5) The check "is a live yield request present for this project" is a `lock.sh` subcommand (name left to the implementer, documented in the header, exit codes stated) so the liveness rule lives in the script and `drive-loop.sh` only calls it. (respec 4)
   - Argument checks in the shell, before any child runs: a missing `<PROJECT_DIR>` or `<mode>`, or a timeout that is not a non-negative integer number of seconds (a decimal such as `1.5`, a non-numeric value, a negative number), exits 2 with a usage line that names `--wait`. A missing owner is not checked here: it reaches the first child, which prints `acquire`'s no-owner message and exits 2, passed through by the rule above.
   - Timeout: when the deadline is reached, one final attempt is made before giving up, so a timeout of 0 makes exactly one attempt. On timeout print the last `HELD <holder summary>` line to stdout and exit 3.
   - Progress: the first refusal prints one stderr line naming the holder and that the waiter asked the drive to stop after its current pass; after that, a stderr progress line naming the holder and the time waited at a fixed interval (implementer picks it, states it in the header; not every poll) so a session reading the background output sees it is alive. (respec 4)
   - A default timeout when the argument is omitted: the implementer picks it and states it in the header. The call runs in the background (manage.md), so the foreground 10 minute Bash limit does not bind it, but it stays below the 2 hour background limit and above the length of a typical drive pass. A poll interval with an environment override (next to `CODE_FACTORY_LOCK_LEASE`), documented in the header, so tests need not sleep for real seconds; the override accepts a value larger than the timeout or the lease (the sleep is then capped as the Structure bullet says). The default poll interval is below half the default lease, and the header states the cap. (respec 5)
   - The header carries the contract: the `--wait` usage, when it waits and when it is `acquire`, the yield request and its liveness rule, the exit codes, the stdout and stderr lines, the default timeout and poll variable. Update the header usage block and the final `usage:` line of the `python3` body.
2. `scripts/drive-loop.sh`: before starting each pass (the top of the pass loop, which also covers a rerun after a failed or limit-paused pass), ask `lock.sh` whether a live yield request exists for this project; when it does, end the loop as it ends after a final pass: log the reason to `reports/drive-<time>.md` (the line names the yield to a waiting session), run the loop's existing lock release, and exit 0. The check is the first thing in each iteration, before the `rm -f "$rerun"` that opens the pass loop today, so a loop that ends for a yield never deletes a queued `rerun` file. (respec 5) The current pass is never interrupted, and a usage-limit or retry sleep is not interrupted either. A loop that ends for a yield does not restart itself from a queued `rerun` file (the exec at the end of the script would otherwise take the lock back from the waiter); the queued answer stays queued, the file in place, for the next start. A loop that starts while a live yield request already exists (waiter still waiting) ends before its first pass the same way. Update the header comment of `drive-loop.sh` to list this stop condition. (respec 4)
3. `commands/manage.md` Manager lock: the example is `$L acquire $PROJECT_DIR <mode> --wait`, and the text says only: run it with `--wait` in the background and continue on `ACQUIRED`. Remove the owner offer and its prompt wording, the wait-example line and timeout/Bash-timeout text, and both Question board exception statements that the branch added (the "Question board" cross-reference in the owner-questions paragraph and the sentence in the `questionBoard` paragraph), so the section and the two Question board statements read as they do at the base. The `HELD` bullet keeps the base text: stop, and under `claude -p` end with `blocked: manager lock held`; `--force` only when the owner says the other manager is gone. It gains one clause: any other non-zero exit (for example 2) means report the script's error and stop. The Auto-upgrade step that takes the lock (`$L acquire`, Manager lock) stays as at the base: it points at Manager lock, which carries the `--wait` form. (respec 5) The "Fresh-session loop" section gains one statement that a loop ends before its next pass when an interactive session is waiting for the lock. The example uses `$L`, never an absolute path. (respec 4)
4. `docs/guide.md` "Manager locks and the footer label": the subcommand list and the `wait` sentence the branch added no longer match the script (no `wait` subcommand); the section says `acquire --wait` from an interactive run waits for a running drive, asking it to stop after its current pass. The drive-loop prose that lists when the loop stops (the section covering `drive-loop.sh`'s passes) gains the yield stop. `README.md` has no `lock.sh` mention at the base.
5. `CHANGELOG.md` `## Unreleased`: replace the branch's `wait` entry with one entry for `acquire --wait` and the loop's yield stop.
6. `tests/acceptance/test_lock.py` and `tests/acceptance/test_drive_loop.py`: cases per Acceptance criteria. `LockCase`'s helpers run `lock.sh` through a blocking `subprocess.run`; the branch's `Popen` helper and `LockWaitTest` are reworked to `acquire --wait`. Each test of waiting needs a live drive-kind holder (a lock written under `CODE_FACTORY_LOCK_OWNER`), since an interactive holder is refused at once. Existing tests keep their assertions; `LockExitCodeTest.test_exit_codes` rows for the argument errors move to `acquire --wait`. `tests/acceptance/fixture.py` keeps the poll variable in `REMOVED_VARS`. `test_drive_loop.py`'s `flock` stub counts calls after pass 1; the new check runs before a pass, so the rerun hand-off case (for example `test_rerun_handoff_releases_output`) must still pass unchanged. (respec 5)

Branch state (eng-117-lock-sh-wait, PR #170): the shell loop, argument checks, poll override, fixture entry, and `LockWaitTest` structure stand; the `wait` subcommand name, its usage lines, the manage.md offer and exception text, and the guide and CHANGELOG wording change.

**Out of scope:** `control.py` or any other caller using `--wait`; a wait for `--force`; waiting on an interactive holder; changing `acquire`'s `HELD` handling or argument messages when `--wait` is absent; changing lease length or the hooks module's renewer; interrupting a running pass or a usage-limit sleep; a `REPO.md` field (no migration needed); `scripts/allow.sh` (it already allows `lock.sh *`).

## Diagrams

```mermaid
flowchart TD
  A["acquire --wait: check PROJECT_DIR, mode, integer timeout in the shell (no mutex)"] -->|bad argument| U["usage line, exit 2"]
  A --> B["child process: lock.sh acquire (takes and drops mutex)"]
  B -->|exit 0| C["remove yield request, print ACQUIRED, exit 0"]
  B -->|"other exit (e.g. 2 no owner)"| G["remove yield request, pass child error through, exit with the child's code"]
  B -->|exit 3 HELD| W{"DRIVE_PASS unset and holder kind drive?"}
  W -->|no| H["print HELD, exit 3 at once"]
  W -->|yes| Y["write or refresh yield request; first refusal and periodic progress line to stderr"]
  Y --> D{"deadline reached?"}
  D -->|no| E["sleep min(poll, time remaining, lease / 2), no mutex held"]
  E --> B
  D -->|"yes (that attempt was the final one)"| F["remove yield request, print last HELD line, exit 3"]
```

```mermaid
flowchart LR
  subgraph loop["drive-loop.sh pass loop"]
    R["read: lock.sh yield check (before rm rerun)"] -->|none| P["act: rm rerun, run the pass"]
    P --> L["record: log, fingerprint"]
    L --> R
    R -->|live request| X["log, release lock, exit 0 (no rerun restart)"]
  end
  Wt["interactive acquire --wait"] -->|"yield request (file in state dir)"| R
  X -->|"lock free"| Wt
```

## Acceptance criteria

- [ ] With a live drive holder (another owner, kind `drive`), `acquire --wait` with a short timeout exits 3 and prints a line starting `HELD ` naming that holder, and the holder's lock file is unchanged; a test fails if the waiter takes the lock over a live holder (the `--force` behavior). (respec 4)
- [ ] An `acquire --wait` started against a live drive holder exits 0 with `ACQUIRED` after the holder releases mid-wait, and the lock file then names the waiter as owner with the requested mode. The test synchronizes on the waiter's first-refusal stderr line (not on a sleep), releases the holder only after reading it, and asserts the waiter had not yet acquired at that point. (respec 4)
- [ ] An `acquire --wait` against a drive holder whose lease then lapses mid-wait acquires once it lapses (lapse the lock file after the first-refusal stderr line is read); a test fails if the attempts share one lease clock instead of each running as a fresh process. (respec 4)
- [ ] With no existing lock, `--wait` acquires on the first attempt and exits 0, and writes no yield request; a timeout of 0 against a live drive holder makes one attempt and exits 3. (respec 4)
- [ ] A holder that releases between the last sleep and the deadline is still acquired. The test sets the poll interval above the timeout, so the only attempt after the release is the deadline attempt, and releases the holder after the first-refusal stderr line; it fails if the wait gives up at the deadline without a final attempt. (respec 4)
- [ ] Under `CODE_FACTORY_DRIVE_PASS=1`, `acquire --wait` against a live drive holder prints `HELD ...` and exits 3 at once (the test sets a timeout far above the test's own bound and asserts it returned promptly, and that no yield request exists afterwards); a test fails if a drive pass waits. Against a live interactive holder, with `CODE_FACTORY_DRIVE_PASS` unset, the same: `HELD` and exit 3 at once, no yield request. (respec 4)
- [ ] While `acquire --wait` is blocked on a live drive holder, a live yield request exists for the project (the lock.sh yield check reports it present); it is removed after the waiter acquires, after it times out, after a non-0/3 child exit, and after it is terminated by a signal; a `drive-<hash>.yield` file whose mtime is `CODE_FACTORY_LOCK_LEASE` seconds or more in the past (set with `os.utime`) is reported absent, and one with a fresh mtime and no live waiter is reported present. A test fails if a killed waiter's request keeps ending drive loops, or if the request is never written. (respec 5)
- [ ] With `CODE_FACTORY_LOCK_LEASE` shorter than the poll override, a waiter blocked on a drive holder that stays live (renewed) for longer than the lease keeps its yield request live: the yield check reports it present after more than one lease has passed. A test fails if the sleep is not capped at half the lease. (respec 5)
- [ ] While a waiter is blocked, a `status` call and a `phase` call by the holder finish while the waiter has not exited; a test fails if the wait holds the mutex across its sleep. (respec 4)
- [ ] A child `acquire` exit other than 0 or 3 (for example `manager.mutex` made a directory, which fails the child's own mutex open but not the shell branch, since the branch never opens it) makes the wait exit non-zero and not 3, without printing `ACQUIRED` and without retrying until the timeout; a test fails if that exit is treated as success or as `HELD`. (respec 4)
- [ ] A waiter that already holds the lock (same owner) gets `ACQUIRED` at once with the mode updated, as `acquire` does.
- [ ] `acquire --wait` with a mode but no owner exits 2 and its stderr carries the same no-owner message `acquire` prints in that case; `--wait` without `<mode>`, with a non-numeric timeout, a decimal timeout, a negative timeout, and together with `--force` each exit 2 with a usage line; rows are added to the exit-code table in `test_lock.py`. The `wait` subcommand no longer exists: `lock.sh wait ...` is rejected as an unknown subcommand (a test pins the exit code `lock.sh` returns for it). (respec 4)
- [ ] `--wait` under a drive owner (`CODE_FACTORY_LOCK_OWNER`) writes a `drive` kind lock the same way `acquire` does (owner and kind from the same rules); one test covers it. (respec 4)
- [ ] `drive-loop.sh` ends before starting its next pass when a live yield request exists, and not otherwise: with the fake `claude` of `test_drive_loop.py`, a yield request raised during pass 1 means pass 2 is never started, the loop exits 0, its lock is released (a second owner's plain `acquire` then succeeds), and its log names the yield or the waiting session as the reason it ended (the test asserts that, not exact wording); with no request the loop runs as before. A test fails if the loop ignores the request, ends on a request whose lease lapsed, or interrupts the running pass. (respec 5)
- [ ] A loop that ends for a yield with a queued `rerun` file (an answer arrived during the pass) does not restart itself: after it exits, the `rerun` file still exists, no second loop started (no further pass ran), and the lock is free (a second owner's plain `acquire` succeeds). A loop started while a live yield request exists ends before its first pass. A test fails if the loop re-execs itself and re-takes the lock, or if the yield check runs after the `rerun` file is removed. (respec 5)
- [ ] Every pre-existing `test_lock.py` and `test_drive_loop.py` case keeps its assertions and passes; `acquire` without `--wait`, `phase`, `release`, `status`, `renew`, `end` output and exit codes are unchanged.
- [ ] `bash -n` and `shellcheck -S warning` pass on `scripts/lock.sh` and `scripts/drive-loop.sh`. (respec 4)
- [ ] `commands/manage.md` Manager lock tells a session to acquire with `--wait` in the background and continue on `ACQUIRED`, offers the owner no wait choice, and names no Question board exception for the lock; the Question board section and the owner-questions paragraph read as at the base. The check is review's reading of the file (no test asserts prompt wording). (respec 4)
- [ ] No `docs/guide.md` or `README.md` subcommand list for `lock.sh` names a `wait` subcommand, and the guide says `acquire --wait` waits for a running drive. (respec 4)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: how each wait attempt runs given the top-level mutex (stale `epoch` risk), whether a final attempt is made at the deadline, decimal timeouts, a child exit other than 0 or 3 (untested hotspot), test synchronization, and two adjacent invariants.
- Changed: each attempt is a fresh `lock.sh acquire` child decided on its exit code; a final attempt at the deadline; integer seconds only; a non-0/3 child exit stops the wait non-zero without `ACQUIRED`; manage.md names the timeout and uses `$L`; Invariants adds "Merging stays gated" and "Plugin paths stay portable"; criteria tagged `(respec 1)`.
- Branch work: none exists yet (ticket not started).

## Re-spec 2 - 2026-11-21

- Underspecified: how the wait offer asks (retro asks in session, others use the board, no lock held), the sleep before the final attempt, what "responsive" means for status and phase, child stderr on success, and a child-error setup that fails the child but not `wait`'s shell.
- Changed: manage.md offer follows Question board; sleep is `min(poll interval, time remaining)`; status/phase criterion is "finish while the waiter is blocked"; child-error example is `manager.mutex` as a directory; child stderr passes through.
- Branch work: none exists yet (ticket not started).

## Re-spec 3 - 2026-11-21

- Underspecified: the board flow for the wait offer (no lock held, asynchronous answer, `questionBoard` unread); the missing-owner message, which `acquire` prints as its no-owner message rather than the usage line; and how the final-attempt test can fail.
- Changed: per the owner's answer (Q129, A) the offer is an in-session prompt in every mode, stated as a Question board exception in all three manage.md places; `wait` checks only path, mode, and timeout in the shell and passes the child's exit code and no-owner message through (diagram's owner check dropped); the final-attempt test sets poll above the timeout; Scope 5 adds a `Popen` helper to `LockCase`.
- Branch work: none exists yet (ticket not started).

## Re-spec 4 - 2026-11-21

- Underspecified: the owner answer (Q130, supersedes Q129) removes the owner question altogether: the script decides to wait (interactive caller, drive holder), a waiter leaves a yield request that `drive-loop.sh` honors between passes, and manage.md only says to acquire with `--wait` in the background.
- Changed: the `wait` subcommand becomes `acquire --wait [timeout]`; added the yield request (liveness, cleanup, a `lock.sh` check), the `drive-loop.sh` stop with no rerun restart, and criteria for both; manage.md loses the offer and every Question board exception; `drive-loop.sh` leaves Out of scope; criteria tagged `(respec 4)`.
- Branch work: the shell retry loop, argument checks, poll override, fixture entry, and `LockWaitTest` structure stand and are renamed to the `--wait` form; the manage.md offer text and Question board edits and the `wait` wording in docs/guide.md and CHANGELOG.md are replaced.

## Re-spec 5 - 2026-11-21

- Underspecified: where the yield check sits against the pass loop's `rm -f "$rerun"` (a check after it deletes the queued answer and no criterion caught it); the yield request's file name and freshness source, so tests could not age or forge one; the sleep's tie to the lease (a large poll override let a live waiter's request lapse); how the shell reads the holder kind; manage.md's non-0/3 exit and Auto-upgrade lock step; the branch's bash 5 clock.
- Changed: the yield check runs before `rm -f "$rerun"` and the no-restart criterion asserts the `rerun` file survives, no second pass runs, and the lock is free; the request is `drive-<hash>.yield` in the state dir with mtime freshness; the sleep is capped at half `CODE_FACTORY_LOCK_LEASE` with a new lease-shorter-than-poll criterion; kind is the first word after `HELD `; the HELD bullet gains an other-exit clause and the Auto-upgrade line stays; the clock must run under bash 4; criteria tagged `(respec 5)`.
- Branch work: everything Re-spec 4 kept still stands; the branch's `EPOCHREALTIME` clock and its uncapped sleep change.

## Rework 1 - 2026-11-21 (review, text)

Review bounced at 797a0ef; every other criterion passed.

Findings:
- `scripts/lock.sh:23-24` (text): header says `yield-requested` exits "2 on bad arguments; prints nothing", but the exit-2 paths print a usage line or error on stderr.

Required fixes:
- [ ] Replace `scripts/lock.sh` lines 23-24 with exactly these lines (lines 25-28 stay as they are):
  ```
  #       Exit 0 when a live yield request exists for the project, 3 when none does; neither prints
  #       anything. Exit 2, with a usage line or error on stderr, on bad arguments or a
  #       $CODE_FACTORY_LOCK_LEASE that is not a positive integer. The request is
  #       drive-<hash>.yield beside the lock files; it is
  ```
