# ENG-111 implementer report 9 (Re-spec 2 pass)

- Ticket: ENG-111 (Bug, high risk). Branch `eng-111-board-lock-state-dir`. Base: origin/main 45576179d9e08788d1d48cd974a656be8fd7c521.
- Tip: 1eb1e5d5dac983da5dc5aa90a2743d2dd9d5c599 (one new commit on top of 0ad74ae).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-111-board-lock-state-dir
- Own-commit check: skipped. The checkout had no `origin/eng-111-board-lock-state-dir` ref before the call. `checkout.sh task` reused the checkout at 0ad74ae, and the tip did not change.

## Status: needs_spec (CHANGELOG item only)

The acceptance test change is done and committed. I did **not** make the CHANGELOG rewording, because the text the re-spec asks for would be false.

Re-spec 2 says: "`control.py:drive` takes no board lock before `write_request`, so `drive` still exits naming `create state dir for drive request`". It asks to reword the Unreleased entry so it claims that step only for `drive`. That premise is wrong.

- `control.py:drive` calls `lock_holder` first (scripts/control.py:162). That runs `lock.sh status`, and `lock.sh` does `mkdir -p` on the same `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory` dir (scripts/lock.sh:27-28).
- So with an uncreatable state dir, `drive` exits 1 at `lock.sh status`, before `write_request` runs.
- The existing test `DriveTest.test_lock_status_failure_exits_1_naming_the_step` (tests/acceptance/test_control.py:196) already asserts exactly this, using the same blocker-file setup. It passes on the branch and on main.

So after this branch, neither `file` nor `drive` reaches `create state dir for drive request` when the state dir cannot be created:
- `file` stops at `append to BACKLOG.md`.
- `drive` stops at `lock.sh status`.

The `Failed("create state dir for drive request")` wrapper in `write_request` stays, but only a race could hit it (the dir vanishing between the two calls).

The re-spec should pick verbatim text for the entry at CHANGELOG.md lines 16-17 ("`control.py file` with `driveOnAnswer: true` now exits 1 naming the step (`create state dir for drive request`) when the per-user state dir cannot be created, instead of printing a traceback."). Options:
- A: delete it. Its user-visible effect no longer happens. The branch's own entry already says `file` now exits 1 at `append to BACKLOG.md`.
- B: "`control.py` names the step (`create state dir for drive request`) instead of printing a traceback when it cannot create the per-user state dir while writing a drive request." This is true of `write_request`, and it names no command whose earlier step catches the failure first.

The criterion "(respec 2) No CHANGELOG.md Unreleased entry claims that `control.py file` exits naming `create state dir for drive request`; the entry for that step names `drive` only" is still unmet on the branch. Its second half can't be met truthfully.

The rest of Re-spec 2 is done.

## Files touched this pass

- `tests/acceptance/test_control.py`:
  - Renamed `FileTest.test_unwritable_state_dir_exits_1_naming_the_step_after_filing` to `test_unusable_state_dir_fails_filing_without_filing`.
  - It now seeds BACKLOG.md with an existing item and records its bytes first.
  - Asserts: exit 1, stderr contains `append to BACKLOG.md`, no `Traceback`, empty stdout, BACKLOG.md bytes unchanged.

## Pre-existing tests edited

- `tests/acceptance/test_control.py:FileTest.test_unwritable_state_dir_exits_1_naming_the_step_after_filing`, now `test_unusable_state_dir_fails_filing_without_filing`.
  - Changes: the rename and assertions above, plus seeding BACKLOG.md so the byte-equality assertion can fail.
  - The ticket rule that allows it: the Re-spec 2 Scope carve-out and the criterion "(respec 2) With `XDG_STATE_HOME` under a regular file, `control.py file` exits 1 ...".
- Earlier passes edited other tests (setup only). Report 6 lists them, and they are unchanged this pass.

## Tests

- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 111 run, OK, 37 skipped (discord.py is not installed locally).
- `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`), the full suite as the manager asked: 518 run, OK.
- Single file: `timeout 300 python3 -m unittest discover -s tests/acceptance -p test_control.py`, run from the checkout: OK.
- Invariant the rewritten test encodes ("No owner answer is lost"): when the board lock cannot be taken, `control.py file` fails cleanly and does not write BACKLOG.md. There is no fallback lock dir and no unlocked append.

## Bug regression at base (edited acceptance spec)

- Scratch checkout `regress-ENG-111` at base 45576179d9e08788d1d48cd974a656be8fd7c521, with the rewritten test_control.py copied in. The scratch checkout has since been removed.
- Command: `cd tests/acceptance && timeout 120 python3 -m unittest test_control.FileTest.test_unusable_state_dir_fails_filing_without_filing`.
- It failed at line 365 with: `AssertionError: 'append to BACKLOG.md' not found in "control.py: create state dir for drive request: [Errno 20] Not a directory: ...`. At the base the item gets filed under the TMPDIR lock, and the failure comes later.

## Mutation checks (test_unusable_state_dir_fails_filing_without_filing)

A scratch script applied each break, ran the single test, and restored the file. `git status` showed only the intended test edit afterwards, and the script was deleted.

| Break | Assertion that failed |
|---|---|
| M1 `bot/board.py:290` `locked` falls back to `tempfile.gettempdir()` when `state_dir()` raises | stderr `assertIn("append to BACKLOG.md")` (got `create state dir for drive request`) |
| M2 `bot/board.py:290-292` `locked` yields unlocked when opening the lock fails | stderr `assertIn("append to BACKLOG.md")` |
| M3 `scripts/control.py:143` names step `file item` | stderr `assertIn("append to BACKLOG.md")` |
| M4 `scripts/control.py:143` raises a bare OSError (uncaught) | `assertNotIn("Traceback")` |
| M5 `scripts/control.py:143` prints to stdout before failing | `assertEqual(done.stdout, "")` |
| M6 `scripts/control.py:143` appends the bullet unlocked, then fails | byte-equality `assertEqual(self.read_backlog(), before)` |
| M7 `scripts/control.py:143` prints the step to stderr and exits 0 | `assertEqual(done.returncode, 1)` |

All breaks were undone, and the tip contains none.

## Doc claims

- No doc or comment sentences were added or changed this pass.
- The commit message says filing "stops at `append to BACKLOG.md` and leaves BACKLOG.md byte-for-byte unchanged". Backed by `control.py:file_item` (catches OSError from `intake.add` at line 143) and `board.locked` (no fallback), and observed in the test run.

## Codegen, build, lint

- codegen and build: not set.
- lint (`commands.lint`): exit 0.

## Invariant check

- No owner answer is lost: upheld. This pass changes only a test.
- Other invariants: none apply to these paths.

## Unverified assumptions

None added.

## Out-of-scope findings

- `~/.local/state/code-factory` holds four `board-*.lock` files, timestamped 2026-11-18 23:26:43 and 23:27:03:
  - board-21298929737f4295
  - board-5b515b779ab65b57
  - board-7cdb56dc7de36488
  - board-ebf9ceb286e2e338
- None of them matches the factory's real QUESTIONS.md or BACKLOG.md path hash.
- After they appeared, I reran `bot/tests` and `test_control.py`, and neither added a file. No other acceptance file imports `board`.
- I could not tell what wrote them. It could have been another process running this branch's code, or an earlier run in this pass. I did not remove them.
