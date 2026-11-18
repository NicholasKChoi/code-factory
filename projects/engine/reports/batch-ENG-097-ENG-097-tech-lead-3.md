# Tech-lead gate: batch ENG-097-ENG-097

## Decision

PASS - draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/148 - base `main` - new - head 7d0bf3a0fabada3b44c45af5f19f6a6c2880e34f
  - Title: `fix: Read the PR JSON in merge-message.sh from stdin, not an argument`

### Merge risk
**low** - a revert fully undoes it, the script's CLI, output lines, and exit codes are unchanged, it touches no `criticalPaths` file, and acceptance tests pin the changed input route.

### Review focus
No hotspots: the change swaps the transport of one datum (argv to stdin) and adds explicit UTF-8 decoding; acceptance tests pin an over-128 KiB body padded inside the summary (so a truncating fix fails), raw UTF-8 under an ASCII stdio encoding, and `PR read failed` for failing, invalid, empty, and non-UTF-8 `gh` output.

## Reviewed

- Range: ffaa861f93ead8c80f7d0b7a31b32fb4ee6ad2d7...7d0bf3a0fabada3b44c45af5f19f6a6c2880e34f (2 commits: 5b9d8f3, 7d0bf3a)
- Files: scripts/merge-message.sh (+8/-5), CHANGELOG.md (+3/-0), tests/acceptance/test_merge_message.py (+77/-4)
- Reviewable LoC: +11/-5 (tests excluded)
- Checked against: INVARIANTS.md (Merging stays gated: the script adds no gh call; the others' paths are not touched), PROJECT.md Open questions (none), criticalPaths (merge-message.sh not listed).
- Stack check: standalone, the diff against main holds only this task's commits. No existing PR before the push.
- No PR body issue line: the ticket's Source (`ENG-091 review 18`) names no GitHub issue. No Preview checks: `Unverified assumptions: none`.

## Non-blocking notes

- `IFS= read -r -d '' prog <<'PY'` returns 1 at heredoc end. That is harmless here because the script uses `set -uo pipefail` without `-e`. If someone later adds `set -e`, the script would exit silently at that line.
- `sys.stdout.reconfigure(encoding="utf-8")` keeps strict error handling. A title or summary holding a lone surrogate (a JSON `\ud800` escape) would raise on print and end in `body build failed` rather than `PR read failed`. I found no producer: `gh` does not emit lone surrogates. This is a note, not a correctness flag.
- The branch was cut before PRs #146 and #147 merged to main. CHANGELOG.md may conflict, and the manager plans to rebase if GitHub reports it.
