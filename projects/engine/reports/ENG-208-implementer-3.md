# ENG-208 implementer report

- Ticket: ENG-208 (Bug, risk high), first pass (no Rework sections).
- Branch: `eng-208-board-migrations-take-board-lock`
- Tip: `682fe0a16686788ecf7977b99b93e453edcde4f2` (one commit on `origin/main` 02c74de)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-208-board-migrations-take-board-lock` (new checkout, so the own-commit check was skipped per common.md)

## Files touched

- `migrations/015-board-followup.sh`: imports `board` from `$(dirname BASH_SOURCE)/../bot`. Each board's read, shape-block check, and `os.replace` now run inside `board.locked(path)`, entered through an `ExitStack` so only a failure to take the lock is caught. On `OSError` it prints `<project>: cannot take the board lock (...); left as it is` to stderr, skips that board, and exits 1 at the end. The header's exit statement is updated.
- `migrations/016-board-retro.sh`: the same change.
- `commands/upgrade.md` Writing a migration: adds the rule that a migration rewriting a file the bot also writes (a `QUESTIONS.md` board) holds `${CLAUDE_PLUGIN_ROOT}/bot/board.py` `locked()` from before its read until after its replace, and exits non-zero with the file unchanged when the lock cannot be taken.
- `tests/acceptance/board_migration.py` (new): the `BoardLockCases` mixin with two cases shared by both migration tests, plus a teardown that kills the process group and checks that the board lock is free.
- `tests/acceptance/test_board_followup_migration.py`, `tests/acceptance/test_board_retro_migration.py`: mix in `BoardLockCases`. `setUp` pins `XDG_STATE_HOME` to a temp dir, `migrate()` passes that env through `run_migration`, and a new `changed_board()` returns the board and its expected result. No pre-existing assertion was changed.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_board_followup_migration.py`: 7 tests, OK.
- `python3 -m unittest discover -s tests/acceptance -p test_board_retro_migration.py`: 7 tests, OK.
- Both were run through `run.sh` in the task checkout. `acceptanceSetup` is empty. The re-run at the final tip (both files together) passed 14/14.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 152 run, OK, 61 skipped (discord.py is not installed, which `## Tooling gaps` notes).

What the tests encode:
- `test_waits_for_the_board_lock_and_keeps_an_answer_written_meanwhile` (criteria 1 and 3):
  - The test holds `board.locked(path)` (the real `bot/board.py`) and starts the migration on a **symlink** to the state dir, so a lock keyed by anything other than the board's real path does not block.
  - It asserts the migration has not exited within 2 s and the board is unchanged.
  - It then writes an answer by atomic replace, as the bot does, and releases the lock.
  - It asserts exit 0 and board == migrated preamble + item + answer.
- `test_a_lock_that_cannot_be_taken_leaves_the_board_and_exits_non_zero` (criterion 2):
  - `XDG_STATE_HOME` is set to a regular file, so `state_dir()` raises `OSError`.
  - It asserts a non-zero exit, the stderr line, and a byte-identical board.
  - It then re-runs with a working state dir and asserts exit 0 and the field added.
- Pre-existing cases (criterion 4): unchanged assertions; all pass.

## Pre-existing tests edited

- `test_board_followup_migration.py` and `test_board_retro_migration.py`, `BoardXMigration.setUp` and `migrate`: `XDG_STATE_HOME` is pinned to a temp dir and passed to the subprocess. Allowed by the ticket Scope ("each pins `XDG_STATE_HOME` to a temp dir in its setup"). No assertions changed.

## Doc claims

- `migrations/015-board-followup.sh` and `016-board-retro.sh` header: "Each board is read and replaced under the lock bot/board.py `locked()` takes, so a concurrent bot write is kept."
  - Makes it true: the migration's `held.enter_context(board.locked(path))` precedes the `open(path)` read and the `os.replace`.
  - `bot/board.py:update` writes under `locked(path)`.
- Both headers: "Exit 0; exit 1 when a board's lock cannot be taken, that board left unchanged (a re-run applies it)."
  - Makes it true: the `except OSError` branch continues before any read or write, and `sys.exit(1 if unlocked else 0)`.
  - The usage exit 2 is unchanged.
- `commands/upgrade.md`: "A migration that rewrites a file the question bot also writes (a `QUESTIONS.md` board) holds `${CLAUDE_PLUGIN_ROOT}/bot/board.py` `locked()` on that file from before its read until after its replace, and exits non-zero, leaving the file unchanged, when the lock cannot be taken."
  - This states a rule for migrations; 015 and 016 above are the only migrations that rewrite a board (ticket Context).
  - `upgrade.md` line 88 (a non-zero exit stops the upgrade) makes the "re-run applies it" consequence hold.

## Pinned outputs

None.

## Bug regression at base

- Scratch `regress-ENG-208` at base `02c74de83f1d2aafe28c78fdd432813edfe29681` (`origin/main`).
- I copied in `board_migration.py` and the two test files and ran `python3 -m unittest discover -s tests/acceptance -p 'test_board_*_migration.py'`: 14 run, 4 failures, all on the new cases' own assertions.
  - `test_waits_for_the_board_lock_and_keeps_an_answer_written_meanwhile` (both migrations) failed at `board_migration.py:54` (`with self.assertRaises(subprocess.TimeoutExpired)`, now line 63): `TimeoutExpired not raised`. The base migration does not wait for the board lock.
  - `test_a_lock_that_cannot_be_taken_...` (both) failed at `board_migration.py:73` (`assertNotEqual(done.returncode, 0)`, now line 82): `0 == 0 : p: added followup to the item shape before thread`. The base rewrites without the lock.
- The scratch was removed.

## Mutation checks

Built from: `at 682fe0a16686788ecf7977b99b93e453edcde4f2 8aba297c7bb8dbd0`. The re-run at the final tip printed the same line, so no test file changed after the breaks.

- Each break was applied to both `migrations/015-board-followup.sh` and `migrations/016-board-retro.sh` (break lines below name 015; 016 has the same lines). Both test files ran after each break, and each item failed in both test classes on the line listed.
- The breaks ran in the `mutate-ENG-208` scratch (`checkout.sh scratch ... mutate-ENG-208 <branch> <branch>`), driven by a script that applies one break, runs the tests, prints each failure's last `board_migration.py` line, then `git checkout --` and `git diff --exit-code`.
- Provisioning: none needed. Stdlib Python only, `codegen` unset, no lockfile, and the task checkout had no uncommitted changes to copy.

| Item | Break | Alternative / note | Failing assertion |
|------|-------|--------------------|-------------------|
| `board_migration.py:36` assertion (teardown: board lock free) | `015:52` after taking the lock, fork a child that `setsid`s, detaches stdio, and sleeps 30 s holding the inherited lock fd | a leaked lock holder outside the process group | `board_migration.py:36` |
| `board_migration.py:52` test, claimed case "waits for the board lock" | `015:52` `held.enter_context(board.locked(path))` -> `pass` | base behavior (no lock) | `board_migration.py:63` |
| `board_migration.py:52` test, claimed case "keeps an answer written meanwhile" | `015:50` read the board into `early` before the `ExitStack`; `015:58` `lines = early` | read before the lock, write under it | `board_migration.py:71` |
| `board_migration.py:63` assertion (blocks on the lock) | `015:20,52` own `alt_locked` (fcntl lock in `board.state_dir()` keyed by `sha1(os.path.abspath(path))`) used instead of `board.locked` | rejected alternative: a second lock implementation keyed differently | `board_migration.py:63` |
| `board_migration.py:65` assertion (board unchanged while waiting) | `015:50` append `x\n` to the board before taking the lock | a write before the lock | `board_migration.py:65` |
| `board_migration.py:70` assertion (exit 0 after waiting) | `015:77` `sys.exit(1 if unlocked else 0)` -> `sys.exit(1)` | | `board_migration.py:70` |
| `board_migration.py:71` assertion (answer kept, field added) | `015:50,58` read before lock (as row 3) | | `board_migration.py:71` |
| `board_migration.py:73` test, claimed case "leaves the board" | `015:53-57` drop `continue` after the `OSError` (proceed unlocked) | rejected alternative: fall back to an unlocked write | `board_migration.py:85` |
| `board_migration.py:73` test, claimed case "exits non-zero" | `015:77` -> `sys.exit(0)` | | `board_migration.py:82` |
| `board_migration.py:82` assertion (non-zero exit) | `015:77` -> `sys.exit(0)` | | `board_migration.py:82` |
| `board_migration.py:83` assertion (lock-failure message) | `015:53` `except OSError` re-raises (traceback, no message) | not catching the lock error | `board_migration.py:83` |
| `board_migration.py:85` assertion (byte-identical board) | `015:53-57` drop `continue` (proceed unlocked) | | `board_migration.py:85` |
| `board_migration.py:87` assertion (re-run exits 0) | `015:77` -> `sys.exit(1)` | | `board_migration.py:87` |
| `board_migration.py:88` assertion (re-run applies the change) | `015:75` `os.replace(path + ".tmp", path)` -> `pass` | | `board_migration.py:88` |

`tree-record.sh` on the task checkout:
- Before the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After removing the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two records are identical.

A first version of the teardown assertion (wait for the process group to be gone) could not be failed by any break, because SIGKILL to the group always reaps it. It was rewritten to assert the board lock is free, as `BotCase.stop` does, before the table above was built.

## Codegen, build, lint

- codegen and build: unset in `REPO.md`.
- lint (`bash -n` on scripts and migrations, `py_compile` on bot, scripts, and tests/acceptance, `shellcheck -S warning`, with shellcheck present at /usr/bin/shellcheck): exit 0, no issues.
- No stage was skipped, and no acceptance spec went unrun.

## Invariant check

- **No owner answer is lost:** upheld. Shown by the lock-wait test and the base regression.
- **State upgrades are never skipped:** upheld. No state format changed, so there is no new migration and no `stateVersion` bump, per the ticket Scope.
- **Rules agree across agents:**
  - I grepped `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for `board.locked`, `locked()`, and "board lock". The only statement is the new one in `upgrade.md`.
  - `upgrade.md`'s existing "another exit stops the upgrade" rule fits the new exit 1.
- **Plugin paths stay portable:** upheld.
  - `upgrade.md` names `${CLAUDE_PLUGIN_ROOT}/bot/board.py`.
  - The migrations locate `bot/` relative to their own file.

## Unverified assumptions added

None. The tests use the real `bot/board.py` `locked()`, and nothing is faked.

## Out-of-scope findings

- None that need a ticket.
- Importing `board` from the plugin's `bot/` dir writes `bot/__pycache__` into the plugin checkout. It is gitignored, and `scripts/decided.sh` already does the same.

## Verdict
verdict: needs_review
tip: 682fe0a16686788ecf7977b99b93e453edcde4f2
