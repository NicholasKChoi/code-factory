# ENG-117 review 10

- Branch `eng-117-lock-sh-wait`, tip `e8e7e4cbf72e75d4c116224f810c5fc03c702a0f`, base `origin/main` (46aff3a). Full review, risk high.
- Scratch: `worktrees/review-eng-117-lock-sh-wait` (removed after this report).

## Verdict: APPROVE

No blocking findings.

## Blocking findings

None.

## Spec gaps

None blocking. See note 1 on the ticket's Type.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| Live holder + short timeout: exit 3, `HELD ` naming holder, lock file unchanged | pass | lock.sh:77-80 prints the last `out` and exits 3; `test_times_out_on_a_live_holder_without_taking_it` asserts rc 3, `HELD `, `owner alice`, `read_lock() == before` (mutation "timeout force-acquires" caught) |
| Holder releases mid-wait: exit 0 `ACQUIRED`, lock names waiter and mode; sync on first-refusal line; not yet acquired at that point | pass | `wait_blocked` reads the first stderr line, asserts `WAITING` prefix, `owner alice`, and `read_lock()["owner"] == "alice"` before release; `test_acquires_once_the_holder_releases_mid_wait` |
| Lease lapses mid-wait: acquires; fails on a shared lease clock | pass | each attempt is a fresh `bash lock.sh acquire` (lock.sh:66), python `epoch` per process; test resets `renewedEpoch` to now with `LEASE=3` after the first refusal, so only a per-attempt clock sees the lapse (shared-clock mutation caught) |
| No lock: first attempt acquires, exit 0; timeout 0 on live holder: one attempt, exit 3 | pass | `test_acquires_a_free_lock_on_the_first_attempt`, `test_timeout_zero_makes_one_attempt` (attempt count via PATH `bash` spy) |
| Release between last sleep and deadline still acquired (poll > timeout) | pass | nap = min(poll, left) (lock.sh:81); `test_final_attempt_at_the_deadline_acquires` with timeout 3, poll 100; a give-up-at-deadline break returns 3 |
| `status` and `phase` finish while the waiter is blocked | pass | `wait` branches before `exec 8>`/`flock 8` (lock.sh:46 vs 91-92) and never opens the mutex; `test_other_calls_run_while_waiting` (10 s timeout, `poll()` is None) |
| Child exit other than 0/3 stops the wait, non-zero not 3, no `ACQUIRED`, no retry | pass | lock.sh:72 `(( rc == 3 )) || exit "$rc"`; `test_other_acquire_exit_stops_the_wait` (mutex as dir; attempts == 1; child error in stderr) |
| Same-owner waiter gets `ACQUIRED` at once with mode updated | pass | `test_holder_reacquires_at_once_with_the_new_mode` (build -> review, timeout 0) |
| No owner: exit 2 with acquire's no-owner message; no mode / non-numeric / decimal / negative timeout: exit 2 with `wait` usage; exit-table rows | pass | lock.sh:51-53; `test_no_owner_passes_acquires_message_through` compares stderr to acquire's; `test_argument_errors_print_the_wait_usage`; 5 rows in `LockExitCodeTest.test_exit_codes` |
| Drive owner writes a `drive` kind lock | pass | child inherits env, so owner/kind rules at lock.sh:39-41 apply; `test_drive_owner_writes_a_drive_lock` |
| Pre-existing `test_lock.py`/`test_drive_loop.py` cases keep assertions and pass; other subcommands unchanged | pass (assertions by reading; pass by implementer's record) | test diff only adds rows and a new class; non-`wait` code paths unchanged except the `usage:` line listing `wait` (the unknown-command message, still exit 2). Implementer ran `test_lock test_drive_loop`: 37 OK |
| `bash -n` and `shellcheck -S warning` pass on lock.sh | pass | I ran `commands.lint` via run.sh: exit 0, shellcheck present, no output |
| manage.md: in-session wait offer in every mode, stated Question board exception with reason, other statements name it, `$L` example, timeout named with Bash timeout above, `claude -p` stop unchanged | pass | manage.md:113, 117-132 (Manager lock), 155-156 (Load state), 477-478 (Question board); 300 s default, 360000 ms Bash timeout; `-p` still ends `blocked: manager lock held` |
| No README or guide.md `lock.sh` subcommand list omits `wait` | pass | guide.md:294-298 lists `wait`; README has no `lock.sh` mention (grep) |
| No INVARIANTS.md regressions | pass | see below |

## Invariants touched

- Rules agree across agents: holds. Every statement of the board-only rule in `agents/`, `commands/`, `pipelines/`, `references/` agrees: manage.md Load state, Owner questions, Question board, Manager lock. manage.md:50 (Auto-upgrade "`HELD` stops the pass as Manager lock says") and managers.md:17 (`--force` takeover) stay true. pipelines/retro.md states only retro's own exception, which does not conflict. docs/guide.md:317 is outside the invariant's paths (note 3).
- Merging stays gated: holds; `wait` runs no `gh`.
- Plugin paths stay portable: holds; the example goes through `$L`.
- State upgrades are never skipped: not touched (no REPO.md field or state format change).
- No owner answer is lost: not touched.

## Points the caller asked about

**bash 5 `EPOCHREALTIME`.** No other script in `scripts/`, `migrations/` or `hooks/` uses a bash 5 feature (grep for `EPOCHREALTIME`, `EPOCHSECONDS`, `BASH_VERSINFO`, `wait -n/-p`, `${x@Q}`), and neither README nor guide.md states a bash version. So this is a new, undocumented runtime floor. Failure mode: I simulated `set -euo pipefail` with an unset variable in the same `usec`/`deadline` shape, and it exits 1 at lock.sh:63, before any child attempt. So under bash 4 `wait` never acquires and never touches a lock, and manage.md:131-132 sends that to "tell the user the script's error output and stop", the same outcome as before this feature. Fail-safe, so not blocking (note 2). A portable fallback is cheap and matches what the siblings already assume: GNU `date` (drive-loop.sh:172, 209-211 use `date +%s` and `date -d`), so `date +%s%6N` gives microseconds on bash 4.

**manage.md Owner questions edit.** Justified. Before it, manage.md:464 said `AskUserQuestion` is used "only when `questionBoard` is false". The new Manager lock text (manage.md:124-127) asks the wait offer with `AskUserQuestion` whatever `questionBoard` says, so leaving that paragraph unchanged would break "Rules agree across agents" (it already conflicted with retro's exception at the base). The edit is one clause that defers to Question board and adds no new rule. The ticket's Scope 2 listed three statements and missed this fourth.

**tests/acceptance/fixture.py edit.** Justified. It adds `CODE_FACTORY_LOCK_POLL` to `REMOVED_VARS`, next to the `CODE_FACTORY_LOCK_LEASE` precedent. Without it, an inherited invalid value (for example `soon`) would make every wait test exit 2, and an inherited large value would change timing. Nothing else reads the variable (grep), so no other suite is affected.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this was skipped.

## Non-blocking notes

1. Ticket Type is Chore, but it adds owner-visible behavior: a new subcommand and a new in-session offer on `HELD`. The review rule makes that a contract finding, or NEEDS_SPEC when it cannot be avoided. I did not raise it, for three reasons. The standalone pipeline offers only Bug or Chore (pipelines/standalone.md:22), so a re-spec has no type to move to. Every pre-existing behavior and test assertion is unchanged (additive), which is the point of the Chore check. And the Chore skip of acceptance-test does not apply, because the diff edits an acceptance spec (`tests/acceptance/test_lock.py`) and manage.md says never to skip it then. The manager must still run acceptance-test. Engine gap to consider: no standalone type for an additive feature.
2. lock.sh:60-63: bash 5 dependency (above). Either use `date +%s%6N` for `usec`, or state "needs bash 5" where runtime needs are documented.
3. docs/guide.md:317 says "every manager mode puts owner questions on `QUESTIONS.md` instead of asking with polls". That was already untrue for retro at the base, and is now untrue for the wait offer too. It is outside the invariant's paths and the ticket's scope; a docs backlog item could name both exceptions.
4. `test_other_calls_run_while_waiting` calls `subprocess.run` directly instead of `self.lock`, to get a 10 s timeout below the 60 s poll. That is needed so a mutex-holding wait fails rather than racing the sleep. Fine as is.
5. Timing margin: `test_times_out_on_a_live_holder_without_taking_it` expects exactly 2 attempts with timeout 1. It would see 1 attempt if the first `acquire` child (code-repo.sh plus python) took over 1 s on a loaded runner. Acceptable; noted in case it flakes on CI.
6. An explicit empty timeout argument (`wait P m ""`) falls back to 300 via `${3:-300}` rather than the usage line. This is harmless, and the ticket does not specify it.

## Linter

`commands.lint` (bash -n over scripts and migrations, py_compile, shellcheck -S warning) through run.sh: exit 0, no findings. shellcheck was present.

## Conventions

- lock.sh: the shell branch follows the script's own style, with `set -euo pipefail` at the top, `bash "...${BASH_SOURCE[0]}..."` for a sibling invocation as at lock.sh:86 (code-repo.sh), and a `lock.sh: ...` stderr prefix as in the python body's messages.
- test_lock.py: the new cases use the `LockCase` helpers (`lock`, `acquire`, `read_lock`, `lock_files`, `lapse`). Argument errors are subTest tables, like `LockExitCodeTest.test_exit_codes` (test_lock.py:200-221). Repeated setup is factored into `wait_blocked` and `count_attempts`. No three blocks differ only in input and expected value.
- Hygiene: no ticket ids, question ids, or process history in the code, tests, CHANGELOG, or commit message.
- CHANGELOG `## Unreleased` entry: reread against the whole diff; every clause holds (default 300 s, poll 5, `ACQUIRED`/`HELD` exits, other exits passed through, separate acquire per attempt, manage.md offer, `-p` stop).

## Doc claims checked

Each item in the implementer's Doc claims list was checked against the code: the lock.sh header (lines 9-17), the lock.sh comment (60-61, a true statement of `$SECONDS`), manage.md:124-132, guide.md:294-298, and CHANGELOG:5-12. All hold. One caveat on manage.md:126 "nothing has been read or written yet": on the auto-upgrade path `REPO.md` `upgrade.auto` was read before the lock. The clause comes from the ticket and matches the existing Manager lock opening sentence, and its parenthetical (`questionBoard` unread) is true. Not a finding.

## Correctness

- lock.sh:66-71: `else rc=$?` takes the `if` condition's status, so the child's exit code passes through, confirmed by the no-owner rc-2 test.
- lock.sh:51: with `$# < 2`, `[[ ... && ... ]]` short-circuits before `$1`/`$2`, so `set -u` does not trip.
- lock.sh:76-82: after a sleep of `left` microseconds, the next check sees `left <= 0`, so there is exactly one deadline attempt and no extra one. Timeout 0 gives exactly one attempt.
- No resource or lock is held across the sleep. A kill during the sleep leaves nothing behind, since the child has exited.
- No unguarded destructive step. The Scripts checklist items on git commands, `-A` staging, and systemd PATH do not apply (no git, no staging, not run from the bot).

## Review checklist (REPO.md)

- Every diff: no REPO.md field or format change, no state format change, `${CLAUDE_PLUGIN_ROOT}` respected, rules consistent (above), CHANGELOG entry present.
- Engine prompts: the new step is run by the manager. It reads the `$L` already defined at manage.md:111 and writes nothing new. Under a headless pass it never asks (the `-p` path ends `blocked`), and `allow.sh:50` already allows `lock.sh *`.
- Scripts: the usage header matches parsing and exit codes. No git commands, no staging, no destructive step.
- Bot, Hook, Shared code: not touched.

## Coverage

Reviewed the full diff: scripts/lock.sh, commands/manage.md, docs/guide.md, CHANGELOG.md, tests/acceptance/fixture.py, tests/acceptance/test_lock.py. Also read managers.md, pipelines/retro.md, pipelines/standalone.md, drive-loop.sh lock usage, allow.sh, and hooks/register.ts lock calls for affected callers. I did not run acceptance tests (per role); pass status comes from the implementer's run and mutation record. There is no UI, so no inspection. The review bot is not configured. LSP was not used (shell and prompt files).
