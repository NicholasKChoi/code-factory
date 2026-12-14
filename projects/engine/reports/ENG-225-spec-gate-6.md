# ENG-225 spec-gate 6

Read at `origin/main`. ticket-lint exited 0 with warnings only.

## Notes

- Lint `sibling-overlap` (ENG-223, 224, 228, 231 on `docs/guide.md`, `commands/manage.md`, `bot/board.py`): ENG-225 edits one log-contents sentence in each doc and only reads `bot/board.py`. The edits are in different paragraphs, so the tickets can run in parallel. At worst a textual merge conflict, not a spec gap.
- Lint `review-only` on the last-but-one criterion (docs list the `board:` mark): it is on prose docs no test can run, so reviewer confirmation is allowed.
- Criterion 72 says an unknown subcommand "including `footer` until ENG-227" exits 2. ENG-227 must change that test row when it adds `footer`. Worth one line in ENG-227's ticket.
- Checked against the base:
  - `drive-loop.sh` creates the log with `: > "$log"` at line 205. The header uses `>>` at line 255, so a mark written between them is not clobbered.
  - The limited pass writes its `pass N: ... changed=` line, then the `cap:`/`issue:` lines, then `paused until` (lines 606-628). This matches the re-spec's pause-before-nochange order.
  - The `not run` line format matches the `reason` rule. The `ended`, `total cost:` and `stopped` lines match.
  - `lock.sh status <PROJECT_DIR>` prints one JSON line per live lock with an `owner` field.
  - `bot/board.py` has `parse` and `is_open`. `is_open` is "no answer and not queued", so "open or answered" is `is_open(i) or i.answer`.
  - The only tests asserting the first log line are `tests/acceptance/test_drive_loop.py:325`, which the ticket names. Line 966 searches, so it is unaffected.
- Risk `standard` is right. No `criticalPaths` symbol is touched, and `scripts/lock.sh` is only called.
- Diagrams, On merge, Unverified assumptions, Depends on, size (about 230 LOC), and the open-questions field all hold. The script is stdlib only and reads no input beyond 5 fields.

## Verdict
verdict: READY
