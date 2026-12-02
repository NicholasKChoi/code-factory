# ENG-211 implementer 7 (Re-spec 1 pass)

- Ticket ENG-211, branch `eng-211-question-bot-bot-tree-mismatch`, tip `92b7c1e7ed0256049abc424240cae6effabb657d` (one new commit on top of 04d67ee), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-211-question-bot-bot-tree-mismatch`. Base 3abbd8d. Not pushed.
- Resumed the existing branch; the sync made no change to own commits (no `checkout.sh task` call was needed: the checkout was used as is).

## Files touched

- `scripts/question-bot.sh`: new `unit_runs_bot` (asks `systemctl --user show -p MainPID --value`; fails closed with exit 1 on a failed or non-numeric answer; true only when main PID > 0 and equals `bot.pid`). The exit-5 branch now needs it. The own-copy case falls through to the existing `stop` plus new own copy. The inside-the-unit message branch is now guarded by `INVOCATION_ID` set. Header corrected: the "restarts it through systemctl" line now covers the enabled unit only; the exit-5 text states the unit-process check and the failed-query exit 1.
- `commands/manage.md`: Bot step exit-5 wording says "the bot it runs no longer matches".
- `docs/guide.md`: systemd paragraph states both not-enabled cases and the failed-query exit 1; the restart sentence now says the enabled service.
- `tests/acceptance/test_question_bot_service.py`: `STUB` answers `show` (`STUB_MAINPID`, `STUB_SHOW_FAIL`); exit-5 tests set up a unit-process bot; new own-copy, not-the-bot, and failed-query tests; inside-the-unit test sets the unit as the bot's process so a new branch firing there would fail it.
- `tests/acceptance/test_question_bot_service_edges.py`: stale-bot-with-disabled-unit test now expects replacement.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p 'test_question_bot_service*.py'` via run.sh: 19 run, 19 pass. `commands.unit` (bot/tests): 155 run, OK (61 skipped, discord.py absent locally). No acceptance spec file was added; only existing acceptance test files were edited (they are the ticket's named Tests).
- Invariants encoded: exit 5 only when the unit's main process is the recorded bot (a unit active with a different main PID, or none, gets the own copy replaced, no systemctl restart/enable call); failed query stops nothing; inside the unit exit 1 and no `needs-you:`.

## Pre-existing tests edited

- `test_question_bot_service.py:test_disabled_unit_with_a_mismatched_bot_running_exits_5_with_the_enable_command` renamed `..._mismatched_unit_bot_running_...` and given a unit-process setup; `test_disabled_unit_with_a_changed_bot_tree_...` given the same setup. Rule: Scope Tests, tests pinning the refusal take the expectation for the kind of bot they set up.
- `test_inside_the_unit_with_a_mismatched_bot_running_exits_1_with_the_restart_command`: the `mismatch_start` helper (single caller) inlined, plus `unit_runs_the_bot()` so the new branch firing there would fail. Assertions unchanged.
- `test_question_bot_service_edges.py:test_disabled_unit_with_stale_bot_running_exits_5_and_leaves_it` became `..._replaces_it` (an own copy: replaced, exit 0). Rule: Scope Tests names it.

## Doc claims

- guide: "with the unit installed but not enabled, `start` runs its own copy and replaces a mismatched own copy itself" - `question-bot.sh` `start` falls to `stop || exit 1` then setsid when `unit_runs_bot` is false (tests `..._mismatched_own_copy_replaces_it`).
- guide: "the bot the unit itself runs (systemd reports it as the unit's main process) ... exits 5 ... If the query for the unit's main process fails, `start` stops nothing and exits 1" - `unit_runs_bot` and the exit 5 branch.
- header and guide "once enabled, later starts restart the bot themselves": `start`'s enabled branch calls `systemctl --user restart`; holds because exit 5 fires only while the unit holds the lock.
- header: "A unit that is stopped, or whose main process is not the recorded bot ... does not count" - `unit_runs_bot` condition.

## Bug regression

Ran the five new/changed tests of both files against base 3abbd8d (scratch `regress-211`, removed): all five new tests and the edges test fail there, e.g. `AssertionError: 1 != 5` (unit bot, changed bot tree), `1 != 0` (own-copy replacement, not-the-bot, edges), and `'main process' not found` in the base stderr (failed query). Command: `cd tests/acceptance && python3 -m unittest test_question_bot_service test_question_bot_service_edges`: 6 failures.

## Mutation checks

`mutation-items.sh` at final tip: `at 92b7c1e7ed0256049abc424240cae6effabb657d 87371717aefc498d`. The table below was run on the final test files (full rerun after the last test edit). Breaks ran in scratch `mutate-211` (removed afterwards); provisioning: `checkout.sh scratch` only (the harness is stdlib-only, no install). `tree-record.sh` of the task checkout before (clean tree, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`) and after (same hash, empty listing) match. Every break is in `scripts/question-bot.sh`; reset with `git checkout --` and `git diff --exit-code` after each. Lines below are `test_question_bot_service.py` unless marked E (`..._edges.py`). The assertion helpers' shared lines (140-157) are reached through the test line.

| item | break | failing assertion |
|---|---|---|
| exit-5 tests (unit bot, changed tree) returncode | exit 1 instead of 5 (base behavior) | 140 (via 165, 176) |
| same, rejected alternative: unit never counts as the bot | `unit_runs_bot` returns false | 140 |
| exit-5 line count 1 `needs-you:` | second `needs-you:` line | 143 |
| enable command on next line | `enable` without `--now` | 144 |
| no `normal-shell:` | extra `normal-shell:` line | 145 |
| bot still running | `stop` before exit 5 | 146 |
| pid/sig unchanged (unit test) | write bad sigfile / pidfile before exit 5 | 166 |
| pid/sig unchanged (tree test) | bad sigfile before exit 5 | 177 |
| no restart call (unit test) | `systemctl restart` before exit 5 | 167 |
| own-copy test returncode 0 | always refuse (exit 5) | 152 (via 184) |
| not-the-bot test; rejected alternative "unit active alone" | `(( main > 0 ))` only | 152 (via 191) |
| started (pid output | message text changed | 153 |
| no `needs-you:` after replace | extra line after started | 154 |
| new signature | old sigfile kept | 155 |
| no restart/enable call | restart, then enable, in own path | 157 |
| failed query returncode 1 | failed query returns false (proceeds, stops bot) | 200 |
| names the query | message reworded | 201 |
| no `needs-you:` on failure | extra line | 202 |
| bot running on failure | `stop` before exit 1 | 203 |
| pid/sig unchanged on failure | bad sigfile before exit 1 | 204 |
| inside-unit returncode 1 | exit 5 there | 213 |
| inside-unit no needs-you | extra `needs-you:` | 215 |
| inside-unit bot running | `stop` before exit 1 | 217 |
| inside-unit; new branch also fires there | drop the `INVOCATION_ID` guard | 213 |
| E:13 returncode 0 | always refuse | E:13 |
| E:14 `started (pid` first | extra leading line on replace path | E:14 |
| E:15 new signature | old sigfile kept | E:15 |
| test defs | covered by the rows of their own test | as above |

The deleted setup assertion (bot pid differs from the test's pid) could not fail by any production break and was removed.

## Build, lint

No codegen or build set. `commands.lint` (bash -n, py_compile, shellcheck -S warning): exit 0. Full `git diff --stat origin/main` shows only the five files above.

## Invariant check

Rules agree across agents: `commands/drive.md` and `commands/file.md` show a non-zero exit's message and stdout; unchanged, still covers `needs-you:`. Merging stays gated: no PR step touched. Plugin paths portable: no absolute path added to manage.md.

## Unverified assumptions

None added beyond the ticket's (the `show -p MainPID --value` query is faked by the `systemctl` stub with `STUB_MAINPID`; it equals `bot.pid` only for the unit's process because `run_foreground` writes `$$` then `exec`s).

## Out-of-scope findings

None. Spec-gate note honored: exit code 5 is used in header, manage.md, and guide.

## Verdict
verdict: needs_review
tip: 92b7c1e7ed0256049abc424240cae6effabb657d
