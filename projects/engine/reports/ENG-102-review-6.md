# ENG-102 review 6

- Branch `eng-102-bot-drive-status-slash-commands`, tip `cfed948bf0ea83ab9791bf59dc84f297f3ea0380`, diff `30c6cce...HEAD` (merge base; `origin/main` has since moved to `bc9fdfa`, a docs-only commit).
- Full review (not delta mode).

## Verdict: APPROVE

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Five commands; `drive`/`status` take only `project`; CONTROL gets the project dir plus the right args; one public followup. **pass**.
   - `test_the_five_commands_and_their_options` checks the parameter dict.
   - `test_each_command_defers_runs_control_and_follows_up_publicly` asserts the argv `assertEqual` per row and the events `[("defer", True, False), ("followup", ...)]`.
   - The implementer's mutation record covers a dropped `--source` and swapped subcommands.
2. Refusals are ephemeral, with no defer and no stub run; the defer comes before CONTROL. **pass**.
   - The refusal table asserts event kinds == `["ephemeral"]` and `ran() == []`.
   - The defer fake records whether the stub had run yet.
3. Reply table: non-zero exit shows stdout, else stderr; timeout is killed and replies `control.py timed out`; output is cut to 2000. **pass**. All of it is one table test, `test_reply_is_stdout_else_stderr_cut_to_the_limit`. The timeout row also checks the pid was reaped.
4. A filing calls neither `intake.add` nor `start_drive` and writes no BACKLOG. **pass**. `test_a_filing_writes_no_backlog_and_starts_no_drive_itself` sets `driveOnAnswer: true`, so the old behavior would have failed it.
5. A real `control.py` run files the item, gets a public duplicate reply on the repeat, and `/status` line 1 is the slug. **pass**. The test adds `TASK-GRAPH.md` and asserts BACKLOG is unchanged after the repeat.
6. A request is removed before the start, starts once with `--from-answer`, and its reason names the source. **pass**. `still_there` is recorded inside the fake `start_drive`. Three sweeps give exactly one start.
7. `booted` covers the first sweep only; an unserved request is left untouched. **pass**. I ran one mutation myself: returning early for a covered request without removing it. The booted test fails, because sweep 2 starts the leftover request before the test resumes. So the deleted `lexists` assertion is not needed.
8. A directory, a fifo, or a raising start does not stop the next project. A `write_alive` failure still takes every request, and the next sweep runs. Unparseable content gives `unknown`. A request without `driveOnAnswer` still starts. A request that vanishes starts nothing. **pass**.
9. Duplicate and symlinked boards are served once, and a symlink-only board's request is found. **pass**.
10. `write_alive` writes realpaths, leaves no temp file, follows `XDG_STATE_HOME`, and real `control.py drive` exits 0. **pass**.
11. `start_boot_drives` returns the set it started, and the existing `BootDriveTest` cases are unchanged. **pass**.
12. Startup coroutine order, the `assertIs` on the booted set, and a slash failure (and a `write_alive` failure) that do not stop startup. **pass**. This is `StartupTest`. `on_ready` reads as: log line, reconnect guard, `await start_up(...)` (`bot/run.py:288-293`).
13. `run.filed` and `run.drive_on_answer` are gone, and `DriveHookTest`, `BootDriveTest`, and the new `DiscoveryProjectsTest` reach `intake.drive_on_answer`. **pass**. A grep finds no remaining references.
14. Docs. **pass**.
    - `docs/guide.md`: the phone paragraph names `/drive` (refused under an interactive manager, one more pass on a running loop) and `/status`, and the `SLASH` node lists all five.
    - `README.md`: the Discord sentence names them, and the Quick start block is untouched.
    - ENG-103's session paragraph is untouched.
15. Unit tests, lint, and acceptance. **pass** for unit and lint, **unverified** for acceptance.
    - Unit: I ran them in the bot venv (discord.py installed): 107 tests, OK.
    - Lint: `commands.lint` rc 0. shellcheck is absent locally and was skipped with a note.
    - Acceptance: `commands.acceptance` is acceptance-test's to run. The diff touches no script or acceptance file.
16. No INVARIANTS regressions. **pass** (see below).

## Invariants touched

- **No owner answer is lost** (`bot/**`): **holds**.
  - `answered_in` changes only in calling `intake.drive_on_answer`.
  - The per-board Sync construction moved verbatim into `start_board`, which still runs past the reconnect guard and in board order.
  - A slash-sync or `write_alive` failure cannot stop the board syncs (tested).
  - Slash handlers do only the owner check and the in-memory `intake.resolve` before `defer`, so they acknowledge inside the 3 s window.
  - A `control.py` hang is bounded at 30 s after the defer.
- The other invariants do not apply: no change under agents, commands, pipelines, templates, migrations, or scripts.

## Spec-checklist

- Key surfaces: none of the CONTEXT.md surfaces changed.
- The names match the design contracts: `CONTROL`, `run_control`, `REQUEST_CHECK`, `write_alive`, `request_loop(boards, booted, interval)`, and the `start_boot_drives` set.
- Scope: nothing out of scope is implemented. There is no heartbeat task, no `lean` key, and no `control.py`/`intake` behavior change; `intake.py` changes only its docstring.
- No invented constants: 30 s, 5 s, and 2000 all come from the design.
- The Discord answer paths still write QUESTIONS.md.

## Design seams

These stay open:
- Unknown request keys are ignored, so a `lean=yes` key stays additive.
- `run_control` is module-level, so a Retry button can call it.
- The request file is the only interface between the writer and the bot.

## Review bot

There is no `reviewBot` block in REPO.md, so this step was skipped.

## Review checklist (REPO.md)

- **Every diff**: no REPO.md field or state format change, and no plugin path in prompts. CHANGELOG `## Unreleased` has the entry. I reread it against the whole branch, including the corrected ENG-100/ENG-101 clauses, and it matches.
- **Rule consistency**: `commands/manage.md:248` still says "the question bot writes them" for Discord filings. That is now untrue (control.py writes them), but ENG-103 owns that sentence (its Scope and criterion), so it is not a finding here.
- **Bot**:
  - Handlers defer inside the window.
  - `request_loop` and `discovery_loop` tasks are kept in `tasks` and end with the process.
  - Drive loops are started detached (`start_new_session`), so they outlive a restart.
  - No board edits.

## Non-blocking notes

- `bot/tests/test_discord.py:331-333`: three blank lines before `test_returns_the_dirs_it_started` inside `BootDriveTest` (pycodestyle E303). Lint does not check it.
- `bot/slash.py:36-38` (`run_control`): only a timeout kills the child. If the awaiting task is cancelled (for example at bot shutdown), `control.py` is left running unreaped. It is also only the direct child that gets killed: a `lock.sh`/`graph.sh` grandchild of a hung `control.py` keeps running. Both are minor, and the ticket asks only for kill-and-await on timeout.
- `bot/slash.py:59-62`: if `run_control` raises after the defer (for example `sys.executable` cannot spawn), no followup is sent. The owner sees "thinking..." until Discord drops it, and the error goes only to discord.py's tree error log. Wrapping it so the reply says the command failed would be friendlier.
- `README.md:77`: "`/drive` starts a drive" is a summary. The guide gives the refusal and queued-pass detail, which is acceptable for an overview sentence.
- The reconnect guard (`if router.syncs`) is pre-existing and still lets a reconnect during the awaited slash sync run startup twice. Two `request_loop`s would still start each request at most once, because the second remove raises `FileNotFoundError`, which is skipped.

## Out-of-scope findings

- Confirmed from the implementer's report, `scripts/control.py` argparse: a one-word summary starting with `-` (`/bug -x`) is parsed as an option and exits 2. `--` is rejected by the subparser.
  - Through the bot this is a small regression: the old in-process `intake.add` filed such a summary.
  - The fix belongs in control.py's `file` parsing; a backlog item is suggested.

## Coverage

- Reviewed in full:
  - `bot/run.py`, `bot/slash.py`, `bot/intake.py` (docstring)
  - `bot/tests/test_discord.py` (all new and changed tests, against the Bar)
  - `docs/guide.md`, `README.md`, `CHANGELOG.md`
- Read for context:
  - `scripts/control.py` (request write, served rule)
  - `bot/intake.py` state paths
  - `commands/manage.md` Backlog intake
- Not run:
  - Acceptance suite: out of role.
  - UI inspection: `commands.preview` is empty and there is no browser UI.
