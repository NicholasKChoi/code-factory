# Tech-lead gate: batch ENG-101-ENG-101

## Decision

PASS: no blockers and no untested hotspots. One draft PR is open.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/157: base `main`, new, head `bdc4aed4f58351354f99d89245c043e08a0a8156`

### Merge risk
**medium** - adds a subcommand to the `control.py` CLI (public surface); backward-compatible, read-only, and a revert fully undoes it

### Review focus
No hotspots: the change is a new read-only subcommand with no consumer yet, and the acceptance tests pin each section's format, the trim order and dropped counts, the section-failure lines, and that no file or lock changes.

## Reviewed

- Commit range `e4260e1..bdc4aed` (3 commits) on top of `origin/main`, which already includes ENG-100.
- Files: `scripts/control.py` (+143/-2), `tests/acceptance/test_control.py` (+224/-1), `CHANGELOG.md` (+5).
- Reviewable LoC: +143/-2, all in `scripts/control.py`.
- Checks:
  - Invariant "Merging stays gated": `status` makes no `gh` call and calls `lock.sh status`, never `acquire`. No other invariant's paths are touched.
  - No `criticalPaths` symbol changed.
  - Nothing reads `status` yet. `allow.sh` already allows `control.py *`.
  - The drive-log regexes match the lines `drive-loop.sh` writes at lines 204, 212, 223, 236, 241, 250, 251, and 252. The `drive-%Y%m%d-%H%M.md` name pattern matches line 89.
  - `graph.sh list status` always prints two tab-separated fields, so unpacking a row is safe.
  - The board state rule matches `board.is_open`.
- `test_control.py` re-run in the scratch: 34 tests passed.

## Non-blocking notes

- `board.parse` exceptions other than `OSError`/`ValueError` would escape `board_section` and exit 1. No production producer was found: `parse` is regex-based and raises nothing else on text.
- `trimmed` caps at `CAP - 1` characters plus print's newline, so the stdout total is at most 1900, which matches `fit`.
