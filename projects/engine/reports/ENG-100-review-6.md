# ENG-100 review 6

- Branch `eng-100-control-py`, tip `a46bb91c55e07d15f87c452c57cf78a25d344a4d`, base `origin/main`. Full review (not delta mode).
- Scratch: `worktrees/review-eng-100-control-py` (removed after this report).

## Verdict: APPROVE

## Blocking findings

None.

## Spec gaps

None blocking. See note 1. Two of the ticket's rules conflict there, but only for a project path of roughly 900 characters or more.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Interactive holder: exit 3, holder summary, no request | pass | `control.py:133-135` checks the lock before `write_request`. `test_interactive_holder_refuses_...` serves the project first, so a broken refusal exits 0 and fails the test. It asserts the request is absent and compares against real `lock.sh` HELD output. |
| 2 | No lock, lapsed lease, live drive holder all write the request (exact content, given source); a drive holder reply names the summary and the extra pass | pass | `test_non_refusing_locks_write_the_request` rows, `^REQUEST$` full match, `endswith("source=Discord\n")`, and `held_summary()` in stdout for the LOOP row. The lapse goes through `lock.sh live()`. |
| 3 | Bot-serves table for drive and file | pass | `test_bot_serves_rule_picks_exit_0_or_4`: 4 rows x 2 actions. The stale row uses `os.utime`, age 35. The "other" row lists `project + "-other"`, so a substring match also fails it. `served()` at `control.py:85-94` uses `>= ALIVE_STALE` (stale at 30 s or more) and an exact line match. |
| 4 | `%r` phase matches lock.sh | pass | `holder_summary` uses the same format string as `lock.sh:85-87`. The test uses the apostrophe phase and compares against lock.sh's HELD output. |
| 5 | Symlink plus trailing slash resolve; a missing dir, a file, or no TASK-GRAPH exits 2 and writes nothing | pass | `control.py:164-166`. `test_symlinked_project_...` and `test_not_a_project_dir_...` (3 paths x 2 actions; state dir and BACKLOG both checked). |
| 6 | Usage errors exit 2 before any state read | pass | argparse `choices` and the empty-summary check run before `realpath` and the project check. `test_usage_errors_...` has 6 rows that check the XDG dir is empty. |
| 7 | `file` source label (default session); opt-in table 0/0/4 | pass | `test_file_without_drive_on_answer_...` and `test_file_with_drive_on_answer_...`, plus the bot-serves file rows. |
| 8 | Duplicate exit 5 from both sources; byte-identical; extending text and other tag appended | pass | `intake.add` compares each line's text before `OWNER_VIA` for equality. Acceptance and unit tests cover both orders, the extending text, and the other tag. |
| 9 | Concurrent filing | pass | `file_together` holds `board.locked` (with `tempfile.tempdir` set to the subprocesses' TMPDIR) while the subprocesses start. Distinct items give `[0]*6`, each bullet once; the same item gives `[0, 5]`. |
| 10 | Deterministic held-lock unit test | pass | `held_add` with the other-item and same-item variants (see note 2 on its 0.5 s window). |
| 11 | stdout cap | pass | `fit` cuts only `text` (`control.py:44-49`) and counts print's newline. `test_long_summary_...` checks `<= 1900`, `w…`, the full bullet in BACKLOG, both commands whole on exit 4, and the fixed tail on exit 0. `test_long_phase_...` covers exit 3. |
| 12 | A lock with no `kind` does not refuse | pass | Refusal needs `kind == "interactive"` exactly; covered by the "live lock without kind" row. |
| 13 | BACKLOG is a dir: exit 1. Request path is a dir: exit 1, no temp file. Repeat replaces; a symlink is replaced, not followed | pass | `IsADirectoryError` is an `OSError` (not `FileNotFoundError`), so it reaches `Failed`. `write_request` unlinks the temp file on `BaseException`. Three tests cover these, with the symlink target checked unchanged. Only `source` is checked for the "newer wins" part; `at` cannot be told apart within one second, and that is acceptable. |
| 14 | `lock.sh status` failure: exit 1, the step named | pass | `test_lock_status_failure_...` (XDG under a regular file); stdout is empty. |
| 15 | Board vs no board on exit 4 | pass | `waiting()`; `test_waiting_reply_...` checks both rows. |
| 16 | `test_intake.py` cases: source, cross-source duplicate, `state_dir` set/empty/unset, request key | pass | New unit tests; the key is compared against `sha1(realpath)` and a symlinked path with a trailing slash. `drive-loop.sh:38,51` realpaths before hashing, so the keys agree. |
| 17 | allow.sh rule, coverage assertion, header names `control` | pass | Shown in the diff. |
| 18 | Existing intake and discord tests unchanged; `run.drive_on_answer` intact | pass | The `test_intake.py` diff only adds tests. `bot/run.py`, `bot/slash.py`, and `test_discord.py` are untouched. |
| 19 | lint, unit, acceptance pass | pass (lint, unit); acceptance unverified | I ran `commands.lint` with shellcheck installed (exit 0) and `commands.unit` (91 tests, OK, 21 skipped because discord.py is absent). I did not run the acceptance suite (acceptance-test's job). The implementer recorded single-file runs of `test_control` and `test_allow_coverage`: 34 tests, OK. |
| 20 | No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. `control.py` runs only `bash lock.sh status`, with no `gh` or git call.
- **No owner answer is lost** (`bot/**`): holds. `intake.add` still reads, checks for duplicates, and replaces BACKLOG.md inside one `board.locked`, and returns `None` on a duplicate. The `bot/slash.py:36` call `intake.add(pdir, kind, summary)` is unchanged and still writes the Discord label by default.
- **State upgrades are never skipped**, **Rules agree across agents**, **Plugin paths stay portable**: no path the diff touches matches them. No REPO.md field or factory state format changes; the per-user state dir sits outside the factory state.

## spec-checklist

Key surfaces, scope, and open questions: names match design M2 Contracts (`SOURCES`, `drive_on_answer`, `state_dir`, `drive_request_path`, `alive_path`, `ALIVE_STALE`). No `status` subcommand and no `bot/run.py` or `slash.py` change. No invented constants (30 and 1900 come from the design). There is no new `gh pr` call.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Linter

`commands.lint` is clean, with shellcheck present at `/usr/bin/shellcheck`. The lint config is `bash -n`, `py_compile`, and `shellcheck -S warning`, so it applies no style rules to Python.

## Conventions

- `control.py` follows `scripts/ticket-lint.py` (the only sibling Python script): a docstring header with usage and exit codes, `main(argv)` returning the code, and `sys.exit(main(sys.argv[1:]))`.
- `test_control.py` follows the exemplar `tests/acceptance/test_lock.py`: `ScratchCase`, `subTest` tables, and shared helpers on the case class.
- The `intake.add` temp-and-replace shape is reused in `write_request`.
- No shipped artifact contains a ticket id or factory pointer.

## Doc claims checked

- `control.py` module docstring, and the `fit`, `holder_summary`, `served`, and `waiting` docstrings: true against the code, except the edge in note 1.
- `intake` module and `add` and `state_dir` docstrings: true. `state_dir` matches `lock.sh:27` and `drive-loop.sh:49` for every value except a literal `~` inside `XDG_STATE_HOME`. `drive_request_path` agrees with `drive-loop.sh:38,51`.
- allow.sh header list: true.
- CHANGELOG: both entries are true against the whole branch diff. "(no `bot.alive` heartbeat lists it)" leaves out the stale case, but "heartbeat" implies a live one, so I did not file it.

## Non-blocking notes

1. **Cap versus fixed parts.** In `control.py:44-49`, when the fixed parts alone are over 1900 characters, `fit` still returns more than the cap. The exit-4 reply prints the project path in up to three commands, so a path of roughly 600-900 characters or more would do this. The ticket says both "every reply ... at most 1900" and "fixed parts never cut", so the code follows the ticket. The module docstring's "at most 1900 characters" overstates this only for such paths. The implementer reported it too. It could go to BACKLOG if anyone cares.
2. **Timing windows in the lock tests.** The unit `held_add` (`bot/tests/test_intake.py`, `worker.join(0.5)`) and the acceptance `file_together` (`procs[-1].wait(timeout=2)`) both depend on time. With correct code they always pass. A lock-dropping mutation is caught only if the worker or subprocess reaches its read or write within the window, which is effectively certain, and the implementer's mutation record shows both caught. A fully deterministic version would have the worker signal when it is about to call `board.locked`.
3. **`file` traceback path.** In `control.py:71`, `intake.drive_request_path` (which runs `state_dir()` and `makedirs`) is called outside the `try` in `write_request`. With `driveOnAnswer: true` and an uncreatable state dir, `file` exits 1 with a Python traceback instead of `control.py: write drive request ...`. The exit code is right and the item was filed. Moving the `path = ...` line inside the `try` would make stderr name the step, but then the `Failed` message needs a path that is not yet computed.
4. **`OWNER_VIA` inside a summary.** A summary containing ` (owner via ` would have its duplicate key, and the exit-5 echo, cut at that point (`intake.add` partition). This follows the ticket's rule literally and is unlikely in practice.
5. **`board` import.** The design says `control.py` imports `intake` and `board`, but it imports only `intake`. `board` would be an unused import, so this is fine.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or format change, and no migration is needed. No agent, command, or pipeline file was touched, so there is no plugin-path or cross-agent rule change. The new allow rule's subject (the always-allowed list) is stated only in the allow.sh header, which was updated. `CHANGELOG.md` `## Unreleased` has the entries.
- Scripts: the usage header matches argparse and the exit codes. There is no git command. lock.sh is called through `PLUGIN`, derived from `realpath(__file__)`, with no reliance on PATH beyond `bash` and `python3`. The only destructive step is `os.replace` of the request file, decided by `lock_holder`; a non-zero exit or bad JSON from lock.sh raises `Failed` and nothing is written.
- Bot: no handler or background task changes. `board.locked` is used for the BACKLOG edit.
- Engine prompts, Hook: no files under those paths.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Coverage

Reviewed every changed file: `scripts/control.py`, `bot/intake.py`, `bot/tests/test_intake.py`, `scripts/allow.sh`, `tests/acceptance/test_allow_coverage.py`, `tests/acceptance/test_control.py`, `CHANGELOG.md`. For context I also read `scripts/lock.sh` (status, live, summary), `scripts/drive-loop.sh` (key derivation), `bot/board.py` (`locked`), `bot/run.py` (`drive_on_answer`, `STATE_DIR`), `bot/slash.py` (the `intake` callers), and design `M2.md` Contracts. The LSP tool was not available; I found callers with grep. I did not run acceptance tests (that is acceptance-test's job).
