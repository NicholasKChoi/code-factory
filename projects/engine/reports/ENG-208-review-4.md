# ENG-208 review (round 4)

Full review of `eng-208-board-migrations-take-board-lock` at `682fe0a` against `origin/main` (02c74de). This is the first review of the ticket. Scratch: `review-eng-208-board-migrations-take-board-lock`.

## Blocking findings

None.

## Acceptance criteria

1. **Pass.** Migration waits for the lock and keeps an answer written meanwhile (015 and 016).
   - `board_migration.py:52-71` holds the real `board.locked(path)`.
   - It asserts the migration has not exited after 2 s (`:63`) and the board is unchanged (`:65`).
   - It then writes an answer by atomic replace and releases the lock.
   - It asserts exit 0 and the result migrated preamble + answer (`:71`).
   - The implementer's mutation "read before the lock, write under it" fails at `:71`, so a read before the lock is caught.
   - The base regression failed at `:63`, the assertion that names the bug.
2. **Pass.** Lock that cannot be taken (`:73-88`).
   - `XDG_STATE_HOME` points at a file, so `state_dir()` raises `OSError`.
   - The test asserts a non-zero exit, the stderr line, a byte-identical board, then that a re-run exits 0 and applies the field.
   - In code (015:50-56, 016:47-53), the `try` wraps only `enter_context`, so only a failure to take the lock is caught. The board is skipped before any read, and the exit is `sys.exit(1 if unlocked else 0)`.
3. **Pass.** Same lock key as `board.locked()`.
   - The migration imports `bot/board.py` itself; there is no second lock implementation.
   - The test runs the migration on a symlink to the state dir, so a lock keyed by `abspath` or anything other than `realpath` would not block.
   - The mutation row "own `alt_locked` keyed by abspath" fails at `:63`.
4. **Pass.** Pre-existing assertions are unchanged.
   - Only `setUp` (pins `XDG_STATE_HOME`) and `migrate()` (passes that env) changed. Both are allowed by the ticket Scope's rule for existing tests.
   - The implementer reports both files passing, 7 tests each.
5. **Pass (review-checked).** `commands/upgrade.md:119-122` states the rule: hold `${CLAUDE_PLUGIN_ROOT}/bot/board.py` `locked()` from before the read until after the replace, and exit non-zero with the file unchanged when the lock cannot be taken. The code matches it.
6. **Pass.** No invariant regressions (below).

## Invariants touched

- **No owner answer is lost**: holds. Both board read-modify-write paths now run under the same lock `board.update` takes (`bot/board.py:305`). The read follows the lock.
- **State upgrades are never skipped**: holds. No state format change. The board end state is the same, so there is no new migration, as Scope says.
- **Rules agree across agents**: holds. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `scripts/` for "board lock", `locked()`, and `board.locked`. The only prose statement is the new one in `upgrade.md`.
  - The new exit 1 fits `upgrade.md:89` ("Any other nonzero exit stops the upgrade").
  - It does not collide with exit 3, which means normal-shell.
- **Plugin paths stay portable**: holds. `upgrade.md` uses `${CLAUDE_PLUGIN_ROOT}/bot/board.py`. The migrations find `bot/` relative to `BASH_SOURCE`, as `scripts/decided.sh:28-33` does.
- **Merging stays gated**: not affected.

## Bug record and mutation record

- **Bug regression.** The implementer ran the new cases at base 02c74de: 4 failures, all on the new cases' own assertions (`:63` TimeoutExpired not raised, `:82` exit 0). The fix lands at the cause the ticket Context names: the unlocked heredoc read and replace.
- **Hash.** `mutation-items.sh <task checkout> origin/main` prints `at 682fe0a16686788ecf7977b99b93e453edcde4f2 8aba297c7bb8dbd0`, identical to the hash in implementer-3's Mutation checks. No acceptance-test report of this ticket exists.
- **Rows.** The script lists 12 items (`board_migration.py:36, 52, 63, 65, 70, 71, 73, 82, 83, 85, 87, 88`). Every item has a row whose failing line is the item's own assertion, or for a test item an assertion in that test. No empty or foreign row.
- **Rejected alternatives.** These are present as working implementations:
  - a second lock keyed differently;
  - an unlocked fallback;
  - a read before the lock.

## Lint

`commands.lint` exits 0: `bash -n`, `py_compile`, and `shellcheck -S warning` (shellcheck present).

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this was skipped.

## Conventions

- Importing `board` from the plugin's `bot/` dir matches `scripts/decided.sh:28-33`: `"$(dirname "${BASH_SOURCE[0]}")/../bot"` passed as an argv, then `sys.path.insert` and `import board  # noqa: E402`.
- The test teardown follows CLAUDE.md and `BotCase.stop` (`tests/acceptance/test_question_bot_stale.py:56-75`): `os.killpg` that ignores `ProcessLookupError`, then an assertion that the lock is free.
- The shared mixin `BoardLockCases` keeps the two new cases written once across both migration tests. It does not reimplement any helper in `fixture.py`.
- No other test runs 015 or 016, so no other test now writes a lock file into the real home.

## Correctness

- `ExitStack` plus `continue`: the lock is released on every path (the skip branches, the replace path, and exceptions). A failed `enter_context` holds nothing.
- The `except OSError` cannot swallow a write error. A read, write, or replace failure inside the block still raises and exits non-zero with a traceback, as before.
- The lock is taken on the path the glob yields. `board.locked` keys by `realpath`, so a state dir reached through a symlink shares the bot's lock (tested).

## Review checklist (REPO.md)

- **Every diff.** No `REPO.md` field or state format change, so there is no migration or bump to check. Plugin paths: ok. Rule consistency: grepped (above).
- **Scripts (migrations/\*\*).** The usage headers match the parsing: exit 2 usage, exit 0, exit 1 on lock failure.
  - The new git-free Python runs only in the state dir passed as `$1`.
  - The destructive step is `os.replace`. It is reached only after the lock is held and the read succeeded, and every failure before it stops the board's write.
  - No reliance on login PATH beyond the existing `python3`.
- **Engine prompts.** The `upgrade.md` rule is for plugin maintainers writing migrations. It adds no runtime step.

## Non-blocking notes

- The lock-wait assertion (`board_migration.py:63`) is timing-based: the migration must not exit within 2 s.
  - Under the base behavior it fails unless bash plus python3 take over 2 s to start, which is very unlikely, so it is not a cannot-fail test.
  - A deterministic alternative would be to wait for a blocked waiter in `/proc/locks`. That is optional.
- On the failure path (`kill_group` after an assertion failure before `communicate`), the subprocess's stdout and stderr pipes are not closed, which may emit a ResourceWarning. This is cosmetic.
- Out of scope, already noted by the implementer: importing `board` writes a gitignored `bot/__pycache__` in the plugin checkout, as `decided.sh` already does.

## Coverage

- **Read in full:** `migrations/015-board-followup.sh`, `migrations/016-board-retro.sh`, `tests/acceptance/board_migration.py`, `tests/acceptance/test_board_followup_migration.py`, the `test_board_retro_migration.py` diff, and the `commands/upgrade.md` Migrate and Writing a migration sections.
- **Sibling code checked:** `bot/board.py` `state_dir` and `locked`, `scripts/decided.sh`, and `tests/acceptance/test_question_bot_stale.py`.
- **Not run (role rule):** no acceptance tests, so the test results rest on the implementer's record.
- **UI inspection:** not applicable, since `commands.preview` is empty and the diff has no UI.
- **LSP:** not used. Callers of the changed code are the upgrade command only (`.sh` migrations run as `bash <file> "$FACTORY_DIR"`).

## Verdict
verdict: APPROVE
tip: 682fe0a16686788ecf7977b99b93e453edcde4f2
