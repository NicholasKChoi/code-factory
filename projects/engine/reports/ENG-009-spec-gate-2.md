# ENG-009 spec gate 2

Verdict: READY

Read at origin/main: scripts/drive-loop.sh, scripts/code-repo.sh, tests/acceptance/fixture.py, commands/manage.md (l.677), docs/guide.md (l.300-310), REPO.md commands, spec-gate-1 report.

## Gate 1 gaps, now closed
1. Rounding: the ticket states a rule (at most 4 decimals, 0.1+0.2 prints 0.3, a sub-cent pass such as 0.0123 not shown as 0). A property, not a guessed string.
2. Guide: Scope requires one clause in docs/guide.md (l.307 area names the log but not cost); criterion 7 matches. Released CHANGELOG history is declared unchanged.
3. Invariants: field now names Merging stays gated with the no-gh-call note.
Also folded in: boolean cost is non-numeric, stub setup notes, usage-limit path excluded from tests.

## Checks
- Grounded: summarize() python heredoc, `read -r result line < <(summarize ...)`, the `ended` line, pass-cap line, failed-pass stop line, rerun exec all exist as described. fixture.py exists; test_drive_loop.py is new. No existing test touches drive-loop.sh, so no test depends on the log format.
- Every exit path that writes `ended` (cap, failed-pass break, normal break) is after the loop, so one total line before `ended` covers them.
- Docs: only the three named places describe the log (usage header, manage.md l.677, guide.md l.307).
- Risk standard, size ~30 LOC, depends none, On merge `none`, diagrams not required, no open questions, unverified assumption listed.
- No throwaway overlap found with other tickets' scope (not exhaustively checked against TASK-GRAPH rows beyond the title).

## Notes (non-blocking)
- Criterion 8 gates on commands.lint and commands.unit only; the new acceptance test is not run by those. Lint does py_compile it. The implementer should run `commands.acceptance` once for the new file (harness-change exception) and record it, or review/acceptance-test stage runs it.
- "Sub-cent not shown as 0" holds only down to 0.00005 at 4 decimals; fine for the stated example, but the implementer could choose to keep more digits for tiny costs.
- Rounded total "0.3" vs "trailing zeros allowed" is consistent; the test should accept either form only if it states so, otherwise assert the exact format the implementer records.
