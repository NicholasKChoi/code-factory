# ENG-266: drive-loop ends with plugin-updated when a script it calls is gone, and resolves guard hooks and lock calls per use

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; No owner answer is lost
- **Unverified assumptions**: a running `bash` keeps reading `drive-loop.sh` from the inode it opened, so `pull-main` replacing or deleting the file mid-run does not corrupt the running loop (git writes a new file rather than editing in place; tests fake the replacement by deleting or rewriting a copy); the question bot starts a loop from a drive request at once when no interactive manager holds or awaits the lock (existing behavior, covered by `test_take_request.py` and the bot tests, not re-run here); Claude Code treats a failing PreToolUse hook command as non-blocking (the design relies on it for the one pass that is already running when a guard is deleted; no test can exercise it)
- **LOC estimate**: 100 (`scripts/drive-loop.sh` about 85: the check, per-call resolver, per-session settings, header; `scripts/drive-end.py` about 10; docs and comments about 5; tests excluded)
- **Depends on**: ENG-265
- **On merge**: none
- **Source**: M7.2; the milestone design's Behavior rules ("running drive loop at a port merge", "hooks at a port merge") and the owner's answer that `plugin-updated` ends like a yield

## Context

Each M7 port merge deletes a `scripts/<name>.sh`, and `pull-main` pulls the change under a running `drive-loop.sh`, which calls its callees by literal path and builds its guard hook commands once at start. This ticket makes the loop notice a missing callee before each claude session and end with reason `plugin-updated` (exit 0, locks released), classified like a yield so the owner is not pinged and a drive request makes the bot restart the loop on the new scripts. It also makes the loop's lock calls and its guard hooks resolve at each use through ENG-265's `script_cmd`, so a port of `lock` or a guard never breaks a live pass.

## Scope

All edits are in `scripts/drive-loop.sh` unless named. The loop's own `.py` port is a later ticket; this one edits only the shell script.

**1. The `plugin-updated` end.**

- A function in `drive-loop.sh` decides whether the plugin is current. It runs (a) once at loop start, after the locks and the debounce and before the existing start-of-loop yield check and `discover_at_start`, and (b) at the top of every pass iteration, before the `lock yield-requested` check and the `next` pick. Every `continue` (retry, usage-limit wait, usage-cap wait, rerun) returns to that top, so every claude session (discovery, a pass, a retry) and the usage probe that follows the top-of-iteration check start only after a check in the same iteration.
- What it checks:
  - Files the loop calls by literal path must exist as files. The set is exactly: the loop's own file (`${BASH_SOURCE[0]}`), `code-repo`, `next`, `discovery`, `usage-cap.py`, and `run-pass.py` under the plugin's `scripts/` (as `.sh` or `.py` as the file is named today at the base: `code-repo.sh`, `next.sh`, `discovery.sh`). The set is one list in the file, kept next to the call lines, so a later port edits the list with the call line.
  - The scripts the loop reaches through the resolver must resolve (`.py` or `.sh` present, through the same inline resolver as item 2): `lock`, and the three guards `agent-cap-guard`, `agent-foreground-guard`, `agent-phase`. A port of one of these never ends the loop; only both forms absent does.
- On a miss the loop appends one log line stating reason `plugin-updated` and naming the missing file, sets `yielded=1` and `passes=no` (at start) or breaks out of the pass loop (between passes), and takes the existing yield end path. That path logs `total cost:` and `ended`, prints the log path, releases the renewer and the manager lock, drops the loop flock, then calls `leave_request` and exits 0 (exit 1 only when `leave_request` fails, as for a yield). The drive request carries `source=drive-loop`, and `lean=yes` for a `--lean` loop, exactly as at a yield stop.
- The exact wording of the log line is the implementer's; `scripts/drive-end.py` recognizes it (item 3).

**2. Per-call resolution of lock calls and the self re-exec.** Every call of `lock` (`acquire`, `renew` in the lock renewer, `release` in the EXIT trap and at loop end, `phase`, `yield-requested`) runs the command `script_cmd("lock", ...)` returns, resolved at that call by a two-line inline Python resolver (`sys.path` to the plugin's `scripts/`, `import plugin`, print the argv NUL-separated), not through the `lock_sh` path variable. The end-of-loop `exec bash "${BASH_SOURCE[0]}" ...` becomes an `exec` of `script_cmd("drive-loop", <same flags>, "$project")`, resolved at the exec. A resolver failure (no form of the script exists) makes that call exit non-zero with the resolver's message on stderr, so each existing exit-status branch applies as for a failing script. The renewer's `|| true`, the `release` calls' output redirect, and `acquire`'s `held` capture keep their shapes.

**3. `scripts/drive-end.py`.** `classify` treats the new end line as class `yield` (the existing class name; no new class). `reason` carries the line's text, `notify` stays no, and `new` items on the board do not change that (as for a yield). The footer's stopped list and the bot sweep read only `end`, `class`, and `notify`, so neither changes; the implementer confirms by test, not by edit. Update the module docstring's `class` and `notify` text and `bot/run.py`'s module docstring sentence "other than to yield to an interactive session" so each also covers the plugin update.

**4. Guard hook commands built per session.** `session_settings` is built once before the loop today (a `python3 -c` block naming `agent-cap-guard.sh`, `agent-foreground-guard.sh`, `agent-phase.sh` as `bash <root>/scripts/<name>`). It moves into `run_claude`, rebuilt at every call (discovery session and every pass session), with each command the string `script_cmd(<guard>)` returns, joined with `shlex`. The matcher, hook order, and the merge into the `--settings` map of other plugins stay as today. With only the `.sh` guards present, the settings value equals today's. The pass driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` carries no hook today and keeps carrying none.

**5. Docs and comments made untrue.** Searched the docs, the README, the prompt directories, the bot, and the scripts for the loop's end conditions, yield, and drive request. Sites:

- `scripts/drive-loop.sh` header: add the `plugin-updated` end to the paragraphs on the yield stop and the drive request; the sentence "The loop does not restart for a queued answer; it leaves a drive request instead" and the drive-request paragraph's "at a yield stop" now also cover this end.
- `scripts/drive-end.py` docstring: `class ... yield` and the `notify` line.
- `bot/run.py` module docstring: "other than to yield to an interactive session".
- `docs/guide.md` "Drives": the **Stops** bullet ("It also stops for an interactive session, and resumes once that session is done") and the **Messages you** bullet ("stops for anything but an interactive session") each omit the plugin update; the implementer writes the replacement against the code.
- No prompt (command, reference, agent, or pipeline) describes the end conditions of the loop.

**Tests.** `tests/acceptance/test_drive_loop.py` (end conditions and per-call resolution, using a fake plugin root such as `driver_plugin` builds) and `tests/acceptance/test_drive_end.py` (classification). A test that pins the guard hook commands (example: `session_hooks` in `test_drive_loop.py`) keeps its expected value while the `.sh` guards exist, since the resolver returns `bash <path>` for them; any other test the change breaks keeps its assertions and changes only its setup. Tests that run the loop in a copy of the plugin root copy ENG-265's resolver module too. The implementer lists every test it edits.

**Out of scope:** the loop's `.py` port; changing a callee's printed name (`next.sh pick`, `discovery.sh due exited`); the `allow` stop text near the proxy-refused line; guard scripts' own ports; `bot/run.py` behavior (the bot already restarts from a drive request); `lock.sh`.

## Diagrams

```mermaid
flowchart TD
  subgraph read["read"]
    S["loop start / top of each pass iteration"] --> C{"literal-path files exist<br/>and lock + guards resolve?"}
  end
  subgraph act["act"]
    C -->|yes| P["yield check, next pick, session with<br/>guard hooks resolved now"]
    C -->|no| E["log plugin-updated line<br/>release renewer + manager lock, drop flock"]
  end
  subgraph record["record"]
    E --> R["leave drive request<br/>(source=drive-loop, lean=yes if --lean), exit 0"]
    R --> D["drive-end: class yield, notify no"]
    R --> B["bot starts the loop again at once"]
  end
  P --> S
```

## Acceptance criteria

- [ ] For each file in Scope item 1's literal-path set (own file, `code-repo`, `next`, `discovery`, `usage-cap.py`, `run-pass.py`, one table row each), removing it from a fake plugin root makes the loop end with exit 0 without starting a further claude session: removed before the loop starts, no session at all (discovery included, with a scanner due); removed during pass 1, no pass 2 session. The log has the `plugin-updated` line naming the file, then the normal `total cost:` and `ended` lines. At the base the loop does not stop for these (a missing `next` reads as an empty pick and runs the pass).
- [ ] For `lock` and for each of the three guards (one row each), the loop continues when only the `.sh` exists, continues when only the `.py` exists, and ends with `plugin-updated` when neither exists. A test fails if a one-form check (only `.sh`) is used for these.
- [ ] After a `plugin-updated` end the manager lock is free and the loop's flock is not held, and a drive request exists with `source=drive-loop`; for a `--lean` loop it holds `lean=yes`, and an existing full request is not downgraded. A failed request write exits 1 and names the request path, as for a yield.
- [ ] `drive-end.py classify` on the log a `plugin-updated` loop wrote prints class `yield`, a reason holding the line's text, and `notify: no`, also when the board holds new open items past the log's mark; logs without that line classify as before. The footer does not list a project whose newest log ends this way. (`test_drive_end.py`, run on a log the loop produced in `test_drive_loop.py` or an equivalent fixture line)
- [ ] The loop's lock calls resolve at each call: with `lock.sh` replaced by a recording `lock.py` stub during pass 1 (no `.sh` left), the `renew` from the renewer, `phase`, `yield-requested`, and `release` after the swap run the `.py` stub with their usual arguments, and the loop neither ends with `plugin-updated` nor loses its lease. The test may shadow `sleep` so the renewer ticks inside the test's time. At the base these calls fail on the missing `.sh`.
- [ ] When the loop ends with a rerun marker present and `drive-loop.sh` has been replaced by a `drive-loop.py` stub, the restart runs the stub with the same flags and project; with only the `.sh` it restarts the `.sh` as today.
- [ ] The `--settings` value of every claude session is built at that session's start: after the test swaps a guard's `.sh` for a `.py` between pass 1 and pass 2, pass 1's hook commands name the `.sh` and pass 2's name the `.py`, and the discovery session's follow the same rule. With only `.sh` guards the settings equal what the base produces, order and matcher included. At the base both passes carry the same commands.
- [ ] Every other pre-existing test of the loop and of `drive-end.py` keeps its assertions.
- [ ] `drive-loop.sh`'s header describes the `plugin-updated` end, and each doc and comment site in Scope item 5 states that the plugin update ends the loop without pinging the owner and that the loop restarts from the request; no remaining statement says the loop stops only for an interactive session without messaging the owner. (review-checked text)
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `bash -n` and `shellcheck -S warning` pass on `drive-loop.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none
