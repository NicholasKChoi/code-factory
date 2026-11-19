# ENG-111 review 13

- Branch: eng-111-board-lock-state-dir, tip b6f84b0841300208ce8119559393cc125d0dfb89, base origin/main (3 commits: 0ad74ae, 1eb1e5d, b6f84b0)
- Mode: full review (first review of this ticket's code), risk high, Type Bug
- Scratch: worktrees/review-eng-111-board-lock-state-dir (removed after this report)

## Verdict: REQUEST CHANGES

## Blocking findings

1. `bot/tests/test_board.py:15`, `bot/tests/test_intake.py:15`, `bot/tests/test_sync.py:16`, `bot/tests/test_discord.py:28` - convention - The diff adds the same five-line `setUpModule` (mkdtemp, rmtree cleanup, `mock.patch.dict(os.environ, {"XDG_STATE_HOME": state})`, start, stop cleanup) four times, once per file. The Bar counts three or more added blocks that repeat the same setup without a helper as a blocking convention finding (common.md, Tests: setup shared by three or more tests goes in a fixture or helper). It matters because the four copies have already drifted in layout: test_board and test_intake leave two blank lines after the function, but test_discord and test_sync leave one before the module constants (PEP 8 E305). The next test module that reaches `board.locked` would need a fifth copy, and a fix to one copy would not reach the others. - Direction: bot/tests has no shared helper module. `bot/fake.py` is a manual terminal tool, not a test helper. Add `bot/tests/state_home.py` with one function, `def isolate():`, that holds the five lines. In each of the four files, import it next to the other test imports (`from state_home import isolate  # noqa: E402`) and replace the function with `setUpModule = isolate`, followed by two blank lines. `bot/tests` is on `sys.path` both under `discover -s bot/tests` and when the tests run from that dir. No assertion changes, so the ticket's rule for existing tests still holds.

No other blocking findings.

## Spec gaps

None.

## Acceptance criteria

- Regression test `bot/tests/test_lock_tmpdir.py` (two processes with different TMPDIR; `answer` waits; both edits land; fails at base): **pass**. I ran it at base myself by checking out base `bot/board.py` and `bot/intake.py` in the scratch, then restored them. It failed with `AssertionError: TimeoutExpired not raised : answer took the lock while the other process held it`. Implementer-6 records the same failure, and also the RCA copy failing on the lost answer at base (`'### Answer\nA' not found`). It passes at the tip. Mutations M11 and M12 in implementer-6 show the two final `assertIn`s each fail on their own.
- A lock taken under one TMPDIR holds against a process under another, and the test fails if the path comes from `gettempdir()` again: **pass**. Mutation M1 in implementer-6 fails the wait assertion, and the base run confirms it.
- Lock under `~/.local/state/code-factory` when `XDG_STATE_HOME` is unset or empty, with a test for both cases: **pass**. `test_lock_lands_in_the_home_state_dir_when_xdg_state_home_is_unset_or_empty` has [unset] and [empty] rows, and both fail at base. Mutations M2 and M3 are recorded.
- `locked` creates a missing state dir, and different boards get different lock files: **pass**. `test_missing_state_dir_is_created_and_each_board_gets_its_own_lock` first asserts the dir is absent, then that `b` is taken while `a` is held and both files exist. It errors at base (FileNotFoundError). M5 and M6 are recorded.
- (respec 1) When the lock cannot be taken, `board.update` raises and the board is byte-for-byte unchanged: **pass**. Two rows (state dir under a regular file; lock path is a directory) assert OSError, `fn` not called, and bytes equal. Both fail at base (`OSError not raised`). M7 through M10 are recorded. `board.locked` (bot/board.py:285-292) has no try/except and reads no TMPDIR.
- `intake.state_dir` behaves as before and nothing imports in a cycle: **pass**. `intake.state_dir` returns `board.state_dir()`, whose body is identical to the old one. `test_state_dir_follows_xdg_state_home_else_home` is unchanged and passes. `board` does not import `intake`.
- The `board.py` docstring no longer says the lock is beside the system temp dir: **pass** (bot/board.py:27-30).
- (respec 2) Existing tests keep their assertions apart from the carve-out, and every edited test is listed: **pass**. The diff adds only `setUpModule` setup in four bot test modules, plus the `file_together` environment patch in test_control.py. All of these are listed in implementer-6. The one changed assertion set is the carved-out acceptance test, listed in implementer-9.
- (respec 2) `control.py file` with `XDG_STATE_HOME` under a regular file exits 1, stderr names `append to BACKLOG.md`, no traceback, BACKLOG.md unchanged; the test is renamed: **pass**. `test_unusable_state_dir_fails_filing_without_filing` seeds BACKLOG.md so the byte-equality assertion can fail. Implementer-9 records it failing at base and seven mutations, each caught by its own assertion. `scripts/control.py:140-143` maps OSError from `intake.add` to `Failed("append to BACKLOG.md")`.
- (respec 3) No Unreleased entry claims the `create state dir for drive request` step: **pass**. The entry is deleted verbatim, and `grep` finds no match in CHANGELOG.md.
- No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- No owner answer is lost (`bot/**`): **holds, and is strengthened**. Every QUESTIONS.md and BACKLOG.md write goes through `board.update` or `intake.add`, which both take `board.locked`. That lock is now one file per board for every process of the user, whatever its TMPDIR. A failure to take the lock raises before `fn` runs and before any write. `sync.handle` (bot/sync.py:189) lets the OSError propagate, so no "Recorded" reply goes out for an answer that was not written. The bot already writes this state dir itself (bot.log, threads, bot.alive), so the bot gains no new failure mode in practice.
- Other invariants: none have `Paths:` that match the diff. No REPO.md field, state file format, or factory state dir layout changes, so no migration is needed.

## Spec checklist

- Key surfaces: QUESTIONS.md is still edited only through `board.py`. No names changed.
- Out of scope: `serve.sh`, stale `/tmp` locks, and `bot/sync.py` are untouched. No migration is added.
- No invented constants. Names state intent.
- Discord answer paths still write QUESTIONS.md through `board.update`.

## Lint

`commands.lint` exits 0, with shellcheck present. No findings.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Conventions

- Exemplar `bot/tests/test_board.py`: `test_lock_tmpdir.py` follows its shape, with an inline sample board (like `SAMPLE` at test_board.py:33), a subprocess run of `board.py`, and subTest tables (like test_intake.py:135-147). The only departure is finding 1.
- Docstrings: `state_dir`'s docstring is unchanged from intake's and still true. lock.sh:27 and drive-loop.sh:49 use the same `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`, and `:-` treats an empty value as unset, which matches `or`. The `locked` docstring and the module docstring match the code.
- CHANGELOG: I read the whole Unreleased entry against the whole branch diff (LESSONS, CHANGELOG rule). Every clause is backed by the code: `board.locked`, `board.update`, and `control.py:file_item`.

## Correctness

No defects found. The lock key and the realpath hash are unchanged. The `with open(...)` closes the lock fd on every path. No fallback path exists. `update` still reads the cap before taking the lock, as on main.

I also ran the unit suite with `HOME` set to a fresh dir and `XDG_STATE_HOME` unset: 111 tests ran, OK, 37 skipped (discord.py is missing locally). The fake HOME stayed empty, so no unit test writes lock files into a real state dir. The acceptance fixture sets `XDG_STATE_HOME` for subprocesses (fixture.py:46), and `file_together` patches it in-process.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or format change. A CHANGELOG entry is present. Rule consistency: no agent, command, pipeline, reference, or doc mentions the board lock's location (grepped for temp dir, tempdir, and gettempdir).
- Bot: no interaction handler changed. Board edits still go through `board.py`, and this change is what makes a concurrent manager edit unable to lose either write across TMPDIRs.
- Scripts: no script changed.

## Non-blocking notes

- `bot/board.py:main` catches only KeyError and ValueError. With an unusable state dir, `board.py add/set/answer/delete` now exits 1 with a Python traceback. The ticket does not ask for a clean message, and the exit code is correct.
- At base, the regression test's 2 s wait catches the bug only when the `answer` process finishes within 2 s. Here it finishes in well under a second, so this is fine.

## Out-of-scope findings

- `bot/run.py:36`: `STATE_DIR = os.path.join(os.environ.get("XDG_STATE_HOME", "~/.local/state"), "code-factory")` treats an empty `XDG_STATE_HOME` as set. That yields the relative path `code-factory`, which differs from `board.state_dir`, lock.sh, and drive-loop.sh. It could call `board.state_dir()` instead. This predates the branch.
- `~/.local/state/code-factory` holds four `board-*.lock` files from 2026-11-18 23:26-23:27, which implementer-9 also noted. My fake-HOME unit run wrote none, so they did not come from the unit suite at the tip.

## Coverage

Files reviewed: CHANGELOG.md, bot/board.py, bot/intake.py, bot/tests/test_board.py, bot/tests/test_discord.py, bot/tests/test_intake.py, bot/tests/test_lock_tmpdir.py, bot/tests/test_sync.py, tests/acceptance/test_control.py. Read for context: bot/sync.py, bot/run.py, scripts/control.py (file_item, drive), scripts/lock.sh, scripts/drive-loop.sh, tests/acceptance/fixture.py, and implementer reports 6, 9, and 12.

I ran no acceptance tests. The acceptance coverage is judged from the test code and implementer-9's run and mutation record. The discord tests skip locally (discord.py is not installed), so their `setUpModule` was read but not executed.
