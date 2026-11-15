# ENG-009 implementer-2 (Rework 1)

Branch eng-009-drive-log-cost-totals, tip 33d756d906109ce6b055277e79aa4e1bdbe7c83b, worktree .claude/code-factory/worktrees/eng-009-drive-log-cost-totals.

Changed: tests/acceptance/test_drive_loop.py only. The six tests are now one `CASES` table (name, steps, env, exit code, optional stop line, per-pass totals, final total) walked by `test_cost_totals` with `subTest`. All rows and expected values are unchanged. Each row builds its own `Scratch()` with `addCleanup` and passes it into `drive(s, steps, **env)`. The class now extends `unittest.TestCase`.

Tests: `python3 -m unittest discover -s tests/acceptance` ran 28 tests, OK.

Mutation: in scripts/drive-loop.sh line 179, `add_cost "$total"` changed to `add_cost 0` (sum reset). Rows "running total..." and "passes without a numeric cost..." failed on the per-pass totals assertion. The change was reverted with `git checkout`, and the committed tree is clean.

Lint, build, and codegen were not re-run; only the test file changed. Docs and comments added: none. No pre-existing tests were edited beyond the restructuring.

Status: needs_review
