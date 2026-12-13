# ENG-225 spec-gate (round 2)

Read at `origin/main`. Lint exited 0 with warnings, judged below.

## Notes

- Lint `sibling-overlap` warnings (ENG-223, 224, 228, 230, 231): the overlaps are in different regions. ENG-223 edits the `bot/board.py` field check and order, while this ticket only imports `parse` and `is_open` from it. The `docs/guide.md` and `commands/manage.md` edits here are the drive-log sentence, which no sibling touches. Safe to run in parallel.
- Lint `review-only` warning on criterion 13: the criterion is on doc prose, so it may be reviewer-confirmed.
- Grounding checked at base: the no-clobber loop and `log=` at `scripts/drive-loop.sh` lines 199-212, the header printf at line 255, and the log line formats (`stopped before pass`, `not run: next.sh pick`, `paused until`, `total cost:`, `ended`) all match. `bot/board.py` has `parse`, `is_open`, and `NEXT` (`^next: Q(\d+)`). `lock.sh status <PROJECT_DIR>` prints JSON lines with an `owner` key. The docs sites exist: `docs/guide.md` line 509, `commands/manage.md` line 1508, and the drive-loop.sh header comment.
- The only test asserting the first log line is `test_drive_loop.py` line 325, which Scope names. Line 966 searches for the header and is unaffected. Line 1398-1399 reads `lines[-2]` and `lines[-1]`, not the start. No other test pins the log start.
- Edge not pinned: a mark path that exists but cannot be read (for example a directory) gives `-` or exit 1. Only a missing path is specified. Either is defensible, so this is non-blocking.
- ENG-226 depends on ENG-225 and ENG-227 depends on ENG-225 in the graph, so the API names are consumed in order.

## Verdict

verdict: READY
