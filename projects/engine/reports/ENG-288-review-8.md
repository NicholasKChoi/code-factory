# ENG-288 review 8

Branch `eng-288-port-serve`, tip `86372b83a9447981b9cd82042e29bfb6cb1c1554`, base `origin/main` 912c806 (equals the model's `origin.commit`, as design/M7.md requires). Full review (first review of this ticket). Scratch `review-eng-288-port-serve`.

## Blocking findings

1. `scripts/serve.py:111` - correctness - `print_log_tail` splits the log with `bytes.splitlines`, which breaks on `\r` as well as `\n`; `tail -20` in the old `serve.sh` counts only `\n` lines. A dev server that prints carriage-return progress (webpack, build spinners) is the normal production input for `start`, and on it the "exited before listening" and "timed out" log tails lose almost all their lines. Reproduced: log of `for i in $(seq 1 30); do echo "line $i"; done; printf "step\r%.0s" $(seq 1 25); echo` - `tail -20` prints `line 12` .. `line 30` plus the progress line (19 `line` lines); `serve.print_log_tail` prints 0 `line` lines (only 19 `step\r` segments and a newline). It breaks the port rule (stdout and stderr lines unchanged) and hides the error an agent needs when a server fails to start. - Direction: read the lines with `f.readlines()` (binary-mode `readlines` splits on `b"\n"` only), keeping the `[-20:]` slice, and add a case in `tests/acceptance/test_serve.py` that starts the command above followed by `; exit 3` with timeout 30 and asserts `line 12` is in stderr and `line 11` is not. It fails at the tip (no `line` text in the tail) and passes after the fix.
   criterion: new: `start`'s log tail, on both the exited-before-listening and the timed-out failure, is the last 20 newline-terminated lines of the log as `tail -20` prints them, also when a line holds carriage returns; a test fails if `\r` counts as a line break.

2. `tests/acceptance/test_serve_model.py:129` - test - the `start-never-idle` and `start-never-stale` transitions (`tests/acceptance/models/serve.json`, "exit 1, server stopped" in criterion 2) end in `idle`, and `is_idle` reads only the pid file and the port. The `start-never` command never listens, so a `serve.py` whose timeout path removes the pid file and leaves the server running passes both transitions; the teardown then SIGKILLs the group before it checks survivors, so nothing fails. Reproduced in the review scratch: replacing `stop(state, port, child, quiet=True)` at `scripts/serve.py:157` with `os.remove(pid_file)` leaves `python3 -m unittest -k start_never test_serve_model` at 8/8 OK. Criterion 1 ("a `serve.py` that diverges on any transition fails that transition's test") and criterion 2 (the `to` predicate reads the process group for "server stopped") fail for this case. - Direction: make `is_idle` also require that the group recorded in `self.p("leader")`, when that file exists, is gone (`wait_for(lambda: not group_alive(pid))`, so a not-yet-reaped zombie leader does not flake it). Precondition: the `start-never` command writes `$$` to `leader` and `exec`s `sleep 300`, so its group stays alive unless serve stops it. Under the break above, `group_alive(leader)` is True after the input (is_idle False, both `start-never` transitions fail); at the tip it is False (is_idle True, both pass). Record that break and the failing transitions in the Mutation checks.

3. `tests/acceptance/test_allow_coverage.py:218` - test - the renamed `test_pinned_shapes_hold` is an item whose name claims "the pinned shapes hold", and the Mutation checks hold an item row for it but no `claim tests/acceptance/test_allow_coverage.py:218` row. A name claim with no claim row is a blocking gap in the record. - Direction: add the claim row to the next implementer report, for example `| claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold | allow.py serve ` start *` row renamed | tests/acceptance/test_allow_coverage.py:222 |`, with the break re-run at the new tip.

## Acceptance criteria

1. `load_model` accepts the model and the test passes on both impls - pass for the first half (`test_serve_model` 52 OK in the review scratch, `sh` from the archive at 912c806); **fail** for "a `serve.py` that diverges on any transition fails that transition's test": finding 2.
2. Transition list - every named case has a transition and exits 0, 1, 2 are each produced; **fail** for "never listens within the timeout (exit 1, server stopped)": the `to` predicate does not read the process group (finding 2).
3. Teardown test - pass. `teardown` kills every recorded group, tolerates `ProcessLookupError`, then fails on a surviving group or listener; the implementer records the dropped-`killpg` mutation failing `ServeModel.test_py_start_http_idle` (cited as line 86; the `self.fail` is at line 89, see notes).
4. Child process gone after `stop` - pass. `test_stop_kills_the_whole_group_not_only_the_leader` checks `getpgid(child) == leader` and that the group is gone; a leader-only `os.kill` leaves `sleep 300` in the group (record row at line 158).
5. Fast exit within the wait - pass. `exit 3` with timeout 30 must return in under 10 s; the recorded `os.kill(pid, 0)` alternative waits the full 30 s.
6. Captured pipes - pass. `communicate(timeout=20)` fails if the server inherits the pipes; `status` then reads `running`.
7. Existing `test_serve.py` cases against `serve.py`, assertions unchanged - pass (diff changes only the interpreter and path in `serve()`; 9 OK).
8. `script_cmd("serve")` resolves to `serve.py`, no `serve.sh` - pass (`test_serve.py:139`).
9. `test_allow_coverage.py` on `serve.py` - pass (20 OK; start/stop/status covered, `restart` one problem).
10. No `serve.sh` call target under agents/commands/pipelines/references/docs/scripts - pass (grep: only the frozen migration test rows, the model's `origin.path`, and the two absence assertions, all under tests/).
11. Docstring matches the base header apart from `.sh` -> `.py` - pass (compared line by line with `git show origin/main:scripts/serve.sh`).
12. `commands.lint`, `test_load_budget.py`, `test_allow_coverage.py` - pass (full lint command run through `run-command.py` in the scratch, exit 0, shellcheck present).
13. No INVARIANTS.md regressions - pass (below).

## Invariants touched

- Rules agree across agents: holds. All four prompt sites (`agents/review.md:53,64`, `references/common.md:128-130`, `commands/init.md:181`, `commands/manage.md:65`) name `serve.py`; the call lines use the quoted `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/serve.py"` form of their neighbours (`agents/review.md:55`).
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` kept).
- Merging stays gated: holds (no `gh` call added).
- State upgrades are never skipped: holds; state dir, `<port>.pid` and `<port>.log` names unchanged, no REPO.md field change.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Pre-existing test edits

`test_serve.py` `serve()` (interpreter and path), and the `test_allow_coverage.py` serve cases (call strings and rule keys to `python3`/`serve.py`) are covered by Scope item 4. Dropping the `bash`/`serve.sh` pass of `test_pinned_shapes_hold_in_both_interpreters` follows from the deletion (allow emits a `.sh` rule only while the file exists) and is within "moves to serve.py"; the added `assertNotIn("serve.sh", base)` has a recorded break.

## Mutation record

`mutation-items.sh check` (task checkout, `origin/main`, implementer-7): exit 0, no missing item or stale hash (it skipped `models/serve.json` as an unrecognized kind). Claim rows read by hand: every new `test_serve.py` test has one claim row per name claim with a failing assertion on that claim; `test_allow_coverage.py:218` has none (finding 3).

## Non-blocking notes

- `scripts/serve.py:166` imitates the coreutils `mkdir -p` line, but names a different path: with `XDG_STATE_HOME` a regular file `blk`, `mkdir -p` prints `cannot create directory ‘blk’`, `os.makedirs` reports `blk/code-factory`. It also always prints curly quotes, while coreutils prints ASCII `'...'` in the C locale (systemd, the bot). The model's `.*` pattern accepts both. The BACKLOG follow-up already drops this line, so I left it as a note.
- `scripts/serve.py:116-120` for a non-integer timeout: `seq` printed its own `seq: invalid ...` stderr line, which the port drops; `inf` looped forever in shell and gives 0 iterations here. Prompts pass integers only.
- `tests/acceptance/test_serve_model.py:28` `group_alive` and `:36` `wait_for` repeat `alive`/`gone` in `tests/acceptance/test_serve.py:112-127`; the model already imports `free_port` from there and could import these too.
- Implementer-7's teardown record cites `test_serve_model.py:86` (the `pass` of the `except`); the failing line is `:89`.
- Implementer out-of-scope finding (unvalidated port in pid/log paths) is the same as the `.sh`; it is not filed in BACKLOG.md as far as I saw.

## Coverage

Reviewed: `scripts/serve.py` (against base `serve.sh` line by line: state dir, argument checks, messages, exit codes, process-group start and stop, wait loop, log tail), `tests/acceptance/models/serve.json`, `tests/acceptance/test_serve_model.py`, `tests/acceptance/test_serve.py`, `tests/acceptance/test_allow_coverage.py`, the four prompt files, `scripts/plugin.py` `script_cmd`, `scripts/run-command.py` (execs bash, so the leader pid is the command's bash), BACKLOG.md follow-up item. Ran in the scratch: `test_serve_model` + `test_serve` (61 OK), the full `commands.lint`, one probe mutation (finding 2, reverted, `git diff --exit-code` clean). Siblings compared: `scripts/run-command.py:15-20` and `scripts/locate.py:12-14` (plugin import and `NAME`), `tests/acceptance/test_locate.py:9-10,87` (plugin import and script_cmd test). No UI changed; `commands.preview` is empty, so no UI inspection. LSP not available. REPO.md Review checklist: Every diff and Scripts sections applied; Engine prompts applied to the four prompt edits (call-shape changes only).

## Required fixes

- [ ] scripts/serve.py:111 - Read the log tail with `f.readlines()` (binary mode, splits on `b"\n"` only) instead of `splitlines(keepends=True)`, keep `[-20:]`, and add a `tests/acceptance/test_serve.py` case: start `for i in $(seq 1 30); do echo "line $i"; done; printf "step\r%.0s" $(seq 1 25); echo; exit 3` with timeout 30, assert exit 1, `line 12` in stderr and `line 11` not in stderr (fails at the tip, where the tail holds no `line` text).
  criterion: new: `start`'s log tail, on both the exited-before-listening and the timed-out failure, is the last 20 newline-terminated lines of the log as `tail -20` prints them, also when a line holds carriage returns; a test fails if `\r` counts as a line break.
- [ ] tests/acceptance/test_serve_model.py:129 - Make `is_idle` also require that the group whose pid is in `self.p("leader")`, when that file exists, is gone (`wait_for(lambda: not group_alive(pid))`), so `start-never-idle` and `start-never-stale` fail when the timeout path leaves the server running. Record the break (`scripts/serve.py:157` `stop(state, port, child, quiet=True)` replaced by `os.remove(pid_file)`: at the tip both transitions pass with it, 8/8 under `-k start_never`) and the failing transitions in the Mutation checks.
- [ ] tests/acceptance/test_allow_coverage.py:218 - Add a `claim tests/acceptance/test_allow_coverage.py:218 pinned shapes hold` row to the Mutation checks, with a break that fails an assertion checking that claim (for example the `allow.py` serve ` start *` row renamed, failing line 222), re-run at the new tip.

## Verdict
verdict: REQUEST_CHANGES
tip: 86372b83a9447981b9cd82042e29bfb6cb1c1554
text-only: no
