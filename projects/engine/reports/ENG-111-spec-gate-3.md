# ENG-111 spec gate (3)

Verdict: NEEDS_SPEC

ticket-lint: no errors, no warnings. Read at origin/main (fetched).

## Gaps

1. Item 16 (untested hotspot, high risk) - Scope and criteria are silent on what `locked` does when the state dir cannot be created or the lock file cannot be opened (read-only HOME, sandbox denial, a file where the dir should be). An implementer may wrap it in a try/except and fall back to the old TMPDIR path or to no lock. That would silently bring back the lost-answer race, and nothing a revert undoes once an answer is dropped. No criterion has a test that fails if the lock is skipped. Fix: add Scope "when the state dir cannot be created or the lock file cannot be opened, `locked` raises and the caller's write does not happen; it never falls back to another dir or runs unlocked", plus a criterion with a test: `XDG_STATE_HOME` pointing under a regular file makes `board.update` raise and leave the board file unchanged.
2. Item 15 (unverified assumptions) - the list says the processes share the filesystem and the state dir path, but the happy path also rests on the sandboxed session being able to create and write `~/.local/state/code-factory`. Tests only fake this. The RCA asserts it only because lock.sh runs there, and control.py already has a failure path for an uncreatable state dir. Fix: add "a sandboxed session can create and write the per-user state dir" to `Unverified assumptions`.

## Checks that passed

- Grounded scope: `bot/board.py:locked` (line 275, `tempfile.gettempdir()` at 278) and the docstring sentence "beside the system temp dir" (line 27) exist as quoted. `bot/intake.py:state_dir` (line 100) matches the described behavior (empty `XDG_STATE_HOME` counts as unset, creates the dir). `intake` imports `board`, so the cycle concern is real. `reports/ENG-111-test_lock_tmpdir.py` exists and the HOLDER/answer shape matches the description.
- Tests that reach `board.locked`: `bot/tests/test_board.py`, `test_intake.py`, and `test_discord.py` (`board.update` at lines 133 and 216; sync). The ticket covers these by rule ("every existing test that reaches `board.locked`"), with the examples non-exhaustive. No test or script references the lock file name or `gettempdir`. `scripts/next.sh` only calls `board.py list` and `free`, which take no lock.
- Criteria are behavioral. No search criterion over code. No stale pinned counts.
- Risk high is right (concurrency trigger; lost owner answer). Invariant "No owner answer is lost" named and consistent. No contracts or dependencies. On merge `none` is fine. Open questions none. Size about 15 LOC. Diagram waiver is fine. Docs: only the board.py docstring mentions the lock location. CHANGELOG is in Scope. No throwaway overlap with other tickets (`serve.sh` is explicitly out of scope).
- Input validation not applicable.

## Notes

- After merge the long-running bot keeps its old code and its `/tmp` lock until restarted, so it does not exclude against new-code writers until then. Consider telling the owner to restart the bot (not an `On merge` item).
- `bot/run.py:36` builds `STATE_DIR` from `os.environ.get("XDG_STATE_HOME", "~/.local/state")`, so an empty `XDG_STATE_HOME` resolves differently there from `intake.state_dir`. It is outside this ticket; file it to BACKLOG.md if the bot's `bot.alive` or request paths matter.
- The regression test's "answerer waits" check uses a 3 s timeout; keep the final assertion on the file contents (the saved test does) so the result does not depend on timing.
