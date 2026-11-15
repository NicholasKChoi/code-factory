# ENG-009 spec gate 1

Verdict: NEEDS_SPEC (three small gaps, none needing the owner)

Read at origin/main: scripts/drive-loop.sh, tests/acceptance/fixture.py, commands/manage.md (~l.672-682), docs/guide.md (~l.300-310), CHANGELOG.md, INVARIANTS.md, REPO.md.

## Gaps

1. Testable criteria (rounding) - the ticket leaves the display format to the implementer and the criterion "The total is shown rounded" pins no rule. A reviewer cannot tell whether whole cents (which would hide per-pass costs like 0.0123) or 6 decimals is acceptable, so the test's expected string is the implementer's guess. Fix: state the property, e.g. "the total is rounded to at most 4 decimal places, trailing zeros allowed, and a sum of 0.1 + 0.2 prints 0.3 (no float artifact)". Alternatively say "at least 4 decimals so a single sub-cent pass is not shown as 0".

2. Testable criteria (docs) - criterion 7 says docs naming what the log records "say it includes the cost total", but docs/guide.md (~l.307) only says "A failed pass stops the loop and is logged in reports/drive-<time>.md" and never names cost. Scope says "fix each statement that stops being complete", which would require no guide change. Implementer must guess whether to add a cost-total sentence there. Fix: either drop the guide from criterion 7 and say only manage.md and the usage header change, or require one clause in the guide stating the log records each pass's cost and the loop total. Note: the CHANGELOG line 435 is released history and must stay unchanged; say so.

3. Invariants - the field lists only "Rules agree across agents". scripts/drive-loop.sh matches `Paths: agents/**, commands/**, pipelines/**, references/**` only via the commands/manage.md edit (fine), but it also matches `scripts/**` of "Merging stays gated". The ticket does not touch PR creation, but the field should name it as adjacent. Fix: add "Merging stays gated (scripts/**; no gh pr calls added)".

## Checks passed

- Grounded: summarize() python heredoc, `read -r result line < <(summarize ...)`, the `ended` line, the pass-cap line, the failed-pass stop line, and the rerun `exec` all exist as described. `tests/acceptance/fixture.py` exists; `test_drive_loop.py` is new. No existing test references drive-loop.sh (bot/run.py only starts it), so no existing test depends on the log format.
- Docs: only the three named places describe the log (commands/manage.md l.677, docs/guide.md l.307, the usage header).
- Risk standard is right: the control flow is untouched and a sum is log-only. No criticalPaths entry applies.
- Unverified assumption (total_cost_usd) is listed. Dependencies none, size ~30 LOC. On merge `none` is valid. Diagrams not required.
- Open question (Chore vs Feature) is cosmetic and non-blocking.

## Notes

- A stub claude needs to answer `plugin list --json` (the script calls it) and emit a system/init record with `code-factory:manage` in slash_commands, or the pass is classed noplugin. Passes that must count as "changed" need the stub to modify TASK-GRAPH.md, and CODE_FACTORY_DRIVE_RETRY_WAIT=0 plus short DEBOUNCE avoids sleeps. The ticket could mention these to save the implementer time; the fixture already supports it.
- Python's `isinstance(x, (int, float))` accepts `true`; a bool `total_cost_usd` should be treated as non-numeric. Worth one line in Scope.
- The usage-limit path is hard to test (sleeps up to wait_s); criteria 5 should not require it, and criterion 1 and 2 are covered by retry via RETRY_WAIT=0.
