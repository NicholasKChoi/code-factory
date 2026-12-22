# ENG-266: drive-loop ends with plugin-updated when a script it calls is gone, and resolves guard hooks and lock calls per use

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; No owner answer is lost
- **Unverified assumptions**: a running `bash` keeps reading `drive-loop.sh` from the inode it opened, so `pull-main` replacing or deleting the file mid-run does not corrupt the running loop (git writes a new file rather than editing in place; tests fake the replacement by deleting or rewriting a copy); the question bot starts a loop from a drive request at once when no interactive manager holds or awaits the lock (existing behavior, covered by `test_take_request.py` and the bot tests, not re-run here); Claude Code treats a failing PreToolUse hook command as non-blocking (the design relies on it for the one pass that is already running when a guard is deleted; no test can exercise it)
- **LOC estimate**: 140 (`scripts/drive-loop.sh` about 125: the check and its file list, the preflight stop log, per-call lock resolution, the resolved restart and its failure branch, per-session settings, header; `scripts/drive-end.py` about 10; docs and comments about 5; tests excluded)
- **Depends on**: ENG-265
- **On merge**: none
- **Source**: M7.2; the milestone design's Behavior rules ("running drive loop at a port merge", "hooks at a port merge") and the owner's answer that `plugin-updated` ends like a yield

## Context

Each M7 port merge deletes a `scripts/<name>.sh`, and `pull-main` pulls the change under a running `drive-loop.sh`, which calls its callees by literal path and builds its guard hook commands once at start. This ticket makes the loop notice a missing callee before each claude session and end with reason `plugin-updated` (exit 0), classified like a yield so the owner is not pinged and a drive request makes the bot restart the loop on the new scripts, while a loop that finds a callee missing before it takes any lock stops loudly, so a broken install cannot cycle silently. It also makes the loop's lock calls, its restart, and its guard hooks resolve at each use through ENG-265's `scripts/plugin.py`, so a port of `lock` or a guard never breaks a live pass.

## Scope

All edits are in `scripts/drive-loop.sh` unless named. The loop's own `.py` port is a later ticket; this one edits only the shell script. `plugin_root` (already made absolute with `realpath` before the `cd "$repo"`) is computed before the preflight below; every path the check and the resolver use is under it, never `${BASH_SOURCE[0]}` read after the `cd`.

**1. The plugin check.** One function decides whether the plugin is complete, and prints the first missing name when it is not. What it checks:

- Files the loop calls by literal path must exist as files under `$plugin_root/scripts/`: the loop's own file (`drive-loop.sh`, by that absolute path), `code-repo.sh`, `next.sh`, `discovery.sh`, `usage-cap.py`, `run-pass.py`, and `plugin.py` (the resolver every resolved call below goes through). The set is one list in the file, kept next to the call lines, so a later port edits the list with the call line.
- Scripts the loop reaches through the resolver must resolve (`.py` or `.sh` present, through `plugin.py`'s `script_cmd`): `lock`, and the three guards `agent-cap-guard`, `agent-foreground-guard`, `agent-phase`. A port of one of these never fails the check; only both forms absent does.

The function runs at three points, and what a miss does depends on the point:

- **Preflight**, once, right after the project dir is validated and before the `code-repo.sh` call (so before the `usage-cap.py` validation, the loop flock, and `lock acquire`). A miss here means the install is incomplete at start (the bot's restart after a `plugin-updated` end lands here when the file is truly gone), so it is a stop the owner hears about: the loop creates its log by the same no-clobber naming rule as any start (`drive-<time>.md`, `_NN` when taken), writes a `stopped:` line naming the missing file and saying the plugin install is incomplete, then `total cost: 0` and `ended`, prints the log path on stdout and one stderr line naming the missing file, and exits 1. It takes no lock, starts no claude session, and leaves no drive request, so nothing restarts it; `drive-end.py` classifies that log as class `stop`, `notify: yes`, through its existing `stopped` rule. This holds also for a `--from-answer` start while another loop of the project runs (the preflight runs before the flock), since the running loop then ends at its own next check.
- **Loop start**, after the locks, the debounce, and the log, and before the existing start-of-loop yield check and `discover_at_start` (a port can land during the debounce).
- **Top of every pass iteration**, before the `lock yield-requested` check and the `next` pick. Every `continue` (retry, usage-limit wait, usage-cap wait, rerun) returns to that top, so every claude session (discovery, a pass, a retry) and the usage probe start only after a check in the same iteration.

A miss at loop start or at an iteration top is the `plugin-updated` end: the loop appends one log line stating reason `plugin-updated` and naming the missing file, sets `yielded=1` and `passes=no` (at start) or breaks out of the pass loop (between passes), and takes the existing yield end path. That path logs `total cost:` and `ended`, prints the log path, stops the renewer, releases the manager lock, drops the loop flock, then calls `leave_request` and exits 0 (exit 1 only when `leave_request` fails, as for a yield). The drive request carries `source=drive-loop`, and `lean=yes` for a `--lean` loop, exactly as at a yield stop. The exact wording of both lines is the implementer's; `scripts/drive-end.py` recognizes the `plugin-updated` one (item 3).

A miss of `lock` (neither form) or of `plugin.py` at a `plugin-updated` end cannot release the manager lock, since `release` resolves through the missing script. On that end a failed `release` does not stop the end path (no `set -e` exit before `leave_request`): the renewer is stopped, and the loop then waits `CODE_FACTORY_LOCK_LEASE` seconds (default 60, the same variable `lock` reads) before it writes the request, so the stale drive lease has lapsed when the request exists and the bot's restart never meets `HELD drive` (which it would treat as "a manager is already running" and drop the request unpinged). This wait happens only when `release` failed; every other end writes the request at once. The wait is the minimal rule: it keeps the bot and `--from-answer` handling unchanged. The request is still written and the exit is still 0. The bot's restart, if the script is still gone, then stops at the preflight, which pings the owner.

**2. Per-call resolution of lock calls and the restart.**

- Every call of `lock` (`acquire`, `renew` in the lock renewer, `release` in the EXIT trap and at loop end, `phase`, `yield-requested`) resolves the script at that call, not through the `lock_sh` path variable. The mechanism is the implementer's: `python3 "$plugin_root/scripts/plugin.py" exec lock <args>` (resolves at run time; exit 127 with one stderr line naming `lock` when neither form exists) serves with no inline Python, or an inline `script_cmd` resolver. A resolver failure makes that call exit non-zero with the message on stderr, so each existing exit-status branch applies as for a failing script. The renewer's `|| true`, the `release` calls' output redirect, and `acquire`'s `held` capture keep their shapes.
- The end-of-loop restart (rerun marker present) resolves `drive-loop` with `script_cmd("drive-loop", <same flags>, "$project")` into an argv before it `exec`s that argv, so a resolver failure takes a branch instead of ending the shell: with neither `drive-loop` form present the loop prints one stderr line naming `drive-loop`, calls `leave_request` (so the queued answer keeps a request for the next start), and exits 1; a failed `leave_request` exits 1 with its own message. The restart passes `--lean` when the loop has it, as today, and runs from the absolute path, so a loop started by a relative path restarts correctly (at the base `exec bash "${BASH_SOURCE[0]}"` runs after `cd "$repo"` and misses a relative path).

**3. `scripts/drive-end.py`.** `classify` treats the `plugin-updated` line as class `yield` (the existing class name; no new class). `reason` carries the line's text, `notify` stays no, and `new` items on the board do not change that (as for a yield). The preflight's `stopped:` line needs no change: it is class `stop` through the existing rule. The footer's stopped list and the bot sweep read only `end`, `class`, and `notify`, so neither changes; the implementer confirms by test, not by edit. Update the module docstring's `class` and `notify` text and `bot/run.py`'s module docstring sentence "other than to yield to an interactive session" so each also covers the plugin update.

**4. Guard hook commands built per session.** `session_settings` is built once before the loop today (a `python3 -c` block naming `agent-cap-guard.sh`, `agent-foreground-guard.sh`, `agent-phase.sh` as `bash <root>/scripts/<name>`). It moves into `run_claude`, rebuilt at every call (discovery session and every pass session), each command the shell string for the guard's current form (`plugin.printed(<guard>)`, or `shlex.join(script_cmd(<guard>))`). The matcher, hook order, and the merge into the `--settings` map of other plugins stay as today. With only the `.sh` guards present, the settings value equals today's. The pass driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` and the usage probe carry no hook today and keep carrying none.

**5. Docs and comments made untrue.** Searched the docs, the README, the four prompt directories, the bot, and the scripts for the loop's end conditions, yield, drive request, and exit codes. Sites:

- `scripts/drive-loop.sh` header: the paragraphs on the yield stop and the drive request (the sentence "The loop does not restart for a queued answer; it leaves a drive request instead" and the drive-request paragraph's "at a yield stop" now also cover the `plugin-updated` end), the sentence "An answer queued after the last pass (while the loop was ending) starts the loop again" (now has the failure branch of item 2), and the header's exit-code statements, which gain the preflight stop's exit 1 and the restart failure's exit 1.
- `scripts/drive-end.py` docstring: `class ... yield` and the `notify` line.
- `bot/run.py` module docstring: "other than to yield to an interactive session".
- `docs/guide.md` "Drives": the **Stops** bullet ("It also stops for an interactive session, and resumes once that session is done") and the **Messages you** bullet ("stops for anything but an interactive session") each omit the plugin update; the implementer writes the replacement against the code.
- The manager's drive reference ("Fresh-session loop") and the drive command describe the loop only by pointing at the header, so they stay true and are not edited. No other prompt describes the end conditions of the loop.

**Tests.** `tests/acceptance/test_drive_loop.py` (end conditions, preflight, per-call resolution, using a fake plugin root such as `driver_plugin` builds, which copies the whole `scripts/` dir and so carries `plugin.py`) and `tests/acceptance/test_drive_end.py` (classification). A test that pins the guard hook commands (example: `session_hooks` in `test_drive_loop.py`) keeps its expected value while the `.sh` guards exist, since the resolver returns `bash <path>` for them; any other test the change breaks (examples: the lock-watch tests built on `WATCH_LOCK_SH`) keeps its assertions and changes only its setup. Tests that run the loop in a copy of the plugin root copy `plugin.py` too. The implementer lists every test it edits.

**Out of scope:** the loop's `.py` port; changing a callee's printed name (`next.sh pick`, `discovery.sh due exited`); the `allow` stop text near the proxy-refused line; guard scripts' own ports; `bot/run.py` behavior (the bot already restarts from a drive request); `lock.sh`.

## Diagrams

```mermaid
flowchart TD
  subgraph read["read"]
    F{"preflight, before code-repo and any lock:<br/>literal files exist, lock + guards resolve?"}
    S["loop start (after locks, debounce, log) /<br/>top of each pass iteration"] --> C{"same check"}
  end
  subgraph act["act"]
    F -->|no| X["stop log: stopped (install incomplete), ended<br/>stderr line, exit 1, no lock, no request"]
    F -->|yes| S
    C -->|yes| P["yield check, next pick, session with<br/>guard hooks resolved now"]
    C -->|no| E["log plugin-updated line, stop renewer,<br/>release manager lock (a failed release goes on), drop flock"]
    P --> S
    P -->|"normal end, rerun marker"| RR{"drive-loop resolves?"}
  end
  subgraph record["record"]
    X --> DS["drive-end: class stop, notify yes"]
    E --> R["leave drive request<br/>(source=drive-loop, lean=yes if --lean), exit 0"]
    R --> D["drive-end: class yield, notify no"]
    R --> B["bot starts the loop again (lands at preflight)"]
    RR -->|yes| EX["exec resolved argv"]
    RR -->|no| RF["stderr line, leave drive request, exit 1"]
  end
```

## Acceptance criteria

- [ ] (respec 1) For each name in Scope item 1's check except the loop's own file (`code-repo`, `next`, `discovery`, `usage-cap.py`, `run-pass.py`, `plugin.py`, and `lock` and each guard with neither form; one table row each), its absence from a fake plugin root before the loop starts makes the loop exit 1 with a stderr line naming it, start no claude session (discovery included, with a scanner due), take no manager lock, and leave no drive request; it writes a log that `drive-end.py classify` reads as class `stop`, `notify: yes`, naming the missing file in `reason`. At the base no row does this (a missing `next` reads as an empty pick and runs the pass; a missing `code-repo.sh` exits under `set -e` with no log).
- [ ] (respec 1) For each name in the literal-path set, the loop's own file included (one table row each), removing it from a fake plugin root during pass 1 makes the loop end with exit 0 and no pass 2 session; the log has the `plugin-updated` line naming the file, then the normal `total cost:` and `ended` lines. A name present at the preflight but absent at the loop-start check (removed during the debounce) ends the loop the same way with no session at all. At the base the loop does not stop for these.
- [ ] (respec 1) For `lock` and for each of the three guards (one row each), the loop runs its passes when only the `.sh` exists and when only the `.py` exists, and ends with `plugin-updated` when neither exists from pass 1 on. A test fails if a one-form check (only `.sh`) is used for these.
- [ ] (respec 1) After a `plugin-updated` end for any name but `lock` and `plugin.py`, the manager lock is free and the loop's flock is not held, and a drive request exists with `source=drive-loop`; for a `--lean` loop it holds `lean=yes`, and an existing full request is not downgraded. A failed request write exits 1 and names the request path, as for a yield.
- [ ] (respec 2) After a `plugin-updated` end for `lock` (neither form) or `plugin.py`, removed during pass 1, the loop still exits 0 with a drive request and its flock free, and its renewer no longer runs. The request is not written before the lease has lapsed: when the request file first exists, another owner's `acquire` already succeeds (the test reads the lock state at the moment the request appears, with a short `CODE_FACTORY_LOCK_LEASE`; `manager=held` at that moment fails it). A test fails if a failed `release` stops the end path before the request is written, and fails if the request is written without waiting the lease. A `plugin-updated` end whose `release` succeeds writes its request with no wait.
- [ ] `drive-end.py classify` on the log a `plugin-updated` loop wrote prints class `yield`, a reason holding the line's text, and `notify: no`, also when the board holds new open items past the log's mark; logs without that line classify as before. The footer does not list a project whose newest log ends this way. (`test_drive_end.py`, run on a log the loop produced in `test_drive_loop.py` or an equivalent fixture line)
- [ ] The loop's lock calls resolve at each call: with `lock.sh` replaced by a recording `lock.py` stub during pass 1 (no `.sh` left), the `renew` from the renewer, `phase`, `yield-requested`, and `release` after the swap run the `.py` stub with their usual arguments, and the loop neither ends with `plugin-updated` nor loses its lease. The test may shadow `sleep` so the renewer ticks inside the test's time. At the base these calls fail on the missing `.sh`.
- [ ] When the loop ends with a rerun marker present and `drive-loop.sh` has been replaced by a `drive-loop.py` stub after the last check, the restart runs the stub with the same flags and project; with only the `.sh` it restarts the `.sh` as today.
- [ ] (respec 1) When the loop ends with a rerun marker present and neither `drive-loop` form exists after the last check, it exits 1 with a stderr line naming `drive-loop`, and a drive request exists with `source=drive-loop` (`lean=yes` for a `--lean` loop). A test fails if the loop ends with neither a request nor that message (the base's failed `exec` leaves neither).
- [ ] (respec 1) A loop started by a relative path to `drive-loop.sh` (from the plugin checkout, as `docs/guide.md` documents) runs its passes with no `plugin-updated` end, and with a rerun marker set at its end restarts the loop. A test fails if the own-file check or the restart uses the relative path after the loop's `cd` into the code repo (at the base the restart fails that way).
- [ ] The `--settings` value of every claude session is built at that session's start: after the test swaps a guard's `.sh` for a `.py` between pass 1 and pass 2, pass 1's hook commands name the `.sh` and pass 2's name the `.py`, and the discovery session's follow the same rule. With only `.sh` guards the settings equal what the base produces, order and matcher included. At the base both passes carry the same commands.
- [ ] Every other pre-existing test of the loop and of `drive-end.py` keeps its assertions.
- [ ] (respec 1) `drive-loop.sh`'s header describes the `plugin-updated` end, the preflight stop, and the restart's failure branch with their exit codes, and each doc and comment site in Scope item 5 states that the plugin update ends the loop without pinging the owner and that the loop restarts from the request; no remaining statement says the loop stops only for an interactive session without messaging the owner. (review-checked text)
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `bash -n` and `shellcheck -S warning` pass on `drive-loop.sh`.
- [ ] A `plugin.py` that is present but fails to import (for example a syntax error) counts as missing: before the loop starts it stops the loop at the preflight like Acceptance criterion 1's `plugin.py` row (exit 1, a stderr line naming `plugin.py`, no session, no manager lock, no drive request, a log classified `stop`/`notify: yes`); a test fails if the check reads that failure as every script present. (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-21

- Underspecified: four names in the check are called before the start check could run (own file, `code-repo`, `usage-cap.py`, `lock`); a missing `lock` cannot be released at the end; the restart `exec` had no failure branch; the own-file check named `${BASH_SOURCE[0]}`, which a relative start breaks after the `cd`; and a truly missing file made the bot restart the loop silently forever.
- Changed: a preflight before `code-repo` and any lock now stops with a notifying `stopped:` log and exit 1 (no request, so the cycle ends at one restart); `plugin.py` joins the checked set; a missing `lock` end tolerates the failed `release` and lets the lease lapse; the restart resolves its argv first and on failure leaves a request and exits 1; every check path is under the absolute `plugin_root`; lock calls may use `plugin.py exec`.
- No branch work exists yet.

## Re-spec 2 - 2026-12-21

- Underspecified: a `plugin-updated` end whose `release` failed wrote its request while the stale drive lease was still held, so the bot's restart met `HELD drive`, exited 0 as "a manager is running", and dropped the request with no ping.
- Changed: the failed-release end waits `CODE_FACTORY_LOCK_LEASE` seconds after stopping the renewer, before writing the request (chosen over a bot/`--from-answer` change: smaller, local to the one end); criterion 5 now asserts the lock is free when the request appears.
- No branch work conflicts; the implementer adds the conditional wait and updates the criterion-5 test's `manager=held` expectation at the write.

## Rework 1 - 2026-12-21 (review)
Source: reports/ENG-266-review-10.md; passed tips: none; bounced tip: 8786ffd8c9966bc2a3403873c32f5e9009a946c8

### Required fixes
- [x] scripts/drive-loop.sh:161-183 - make the inline resolver's "every name resolves" outcome one an uncaught exception cannot produce (for example: exit 0 with no output when all resolve, print the name when one is missing; `plugin_missing` returns 1 only on rc 0 with empty output, echoes the output on rc 0 with output, and prints `plugin.py` on any non-zero rc), so a `plugin.py` that fails to import stops the preflight and ends a running loop with `plugin-updated`, as the comment at :161-162 states. Add a row to `test_a_script_missing_at_start_stops_the_loop_loudly` (`tests/acceptance/test_drive_loop.py:2087`) where `plugin.py` exists but raises on import. Before the fix the loop exits 1 with "a manager is already running" on stderr. After it, the loop exits 1 with the install-incomplete line naming `plugin.py`, with no lock, no session, and no request. The test fails when `:178`/`:181` go back to the `sys.exit(1)` / `rc == 1` mapping.
  criterion: new: A `plugin.py` that is present but fails to import (for example a syntax error) counts as missing: before the loop starts it stops the loop at the preflight like Acceptance criterion 1's `plugin.py` row (exit 1, a stderr line naming `plugin.py`, no session, no manager lock, no drive request, a log classified `stop`/`notify: yes`); a test fails if the check reads that failure as every script present.
