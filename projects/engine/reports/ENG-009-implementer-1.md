# ENG-009 implementer report 1

Status: needs_review
Branch: eng-009-drive-log-cost-totals, tip 51aa6afcd16170640d4f28c95392797be7ea60b3 (base 118c181)
Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-009-drive-log-cost-totals

## Files
- scripts/drive-loop.sh: summarize() prints `<status> <cost> <summary>` (cost is a finite non-bool number, else `-`); new add_cost() sums with Decimal and returns exact and display totals; per-pass line gains `total=`; `total cost: X` line before `ended` (all exit paths); usage header updated.
- commands/manage.md, docs/guide.md: log description mentions cost total.
- CHANGELOG.md: Unreleased entry.
- tests/acceptance/test_drive_loop.py: 6 cases on a stub CLAUDE_BIN.

## Display format
Total rounded to 4 decimals, trailing zeros and a trailing dot stripped (0.1+0.2 -> `0.3`, 0.0123 -> `0.0123`, none -> `0`). Exact sum kept internally as Decimal of each cost's repr. The per-pass `cost=` field now shows `-` instead of `None` for non-numeric (previously raw value).

## Tests
Acceptance: 6 new pass; full acceptance 33 OK; unit 67 OK (18 skipped, discord.py); lint (bash -n, py_compile) OK. Build/codegen: not set.
Invariants encoded: running sum carries across passes; non-numeric (bool, null, absent, string, no result) adds nothing and does not crash; failed/retried passes count; total shown on failed-stop and pass-cap exits; rounding.
Pre-existing tests edited: none.

## Mutation checks (all undone; script restored, diff clean)
- reset total each pass (drive-loop.sh add_cost call): 5 tests fail on `Lists differ` totals.
- remove bool exclusion: test_passes_without_numeric_cost_add_nothing errors (Decimal("True") crashes the loop, so the log lacks the final line); fails, though not on an assertion naming bool.
- rounding 0.0001 -> 0.01: test_sub_cent fails `['0.01'] != ['0.0123']`.
- delete final `total cost:` line: 6 tests fail on the missing line.
- cost-less pass zeroes total: 2 tests fail on totals.

## Doc claims
- drive-loop.sh header: "with its cost and the running total of pass costs (USD, 4 decimal places at most); the log ends with the loop total" - per-pass `total=` and final `total cost:` printf.
- manage.md: "with the running cost total and the loop total at the end" - same.
- guide.md: "which records each pass's cost and the loop total" - same.
- CHANGELOG entry - same.

## Notes
- The loop's lock renewer leaves an orphan `sleep 20` holding inherited pipes, so a captured-pipe run waits ~20s; the test sends output to a file instead. Out-of-scope finding: scripts/drive-loop.sh `renewer` kill leaves its `sleep` child (a caller capturing the loop's output via pipes blocks up to 20s after exit).
- Non-finite costs (NaN/Infinity) are also treated as non-numeric.
- Unverified assumptions: none added.
- Invariants: no gh calls added; loop control untouched; three docs agree.
