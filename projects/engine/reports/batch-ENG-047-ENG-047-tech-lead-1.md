# Tech-lead: batch ENG-047-ENG-047

## Decision
PASS - PR opened (draft).

## PRs (bottom to top)
- ENG-047: https://github.com/NicholasKChoi/code-factory/pull/95 - base `main` - new - head `4f419ec15c1a335c29edf37442181869023926ab`

## Merge risk
**low** - a revert fully undoes it, no `criticalPaths` symbol changes (`decide_reconcile` and `guard_replay` are not listed), exit codes stay within the documented set, and acceptance tests pin both failing probes and the guard's probe.

## Review focus
No hotspots: the change only turns a git failure that used to read as "no" into an exit 1 before any move; a genuine "not an ancestor" takes the same path as before, and acceptance tests fail each of the three probes with status 128 and assert the exit, the message, and an unchanged checkout.

## Reviewed
- Range: origin/main (merge-base) ..4f419ec (3 commits: e26ff98, 95002f5, 4f419ec)
- Files: scripts/checkout.sh (+12/-6), tests/acceptance/test_checkout.py (+18/-13), CHANGELOG.md (+3)
- Checked: every `is_ancestor` call site is in a condition context (`if`, `||`), so its `return 1` does not fire the ERR trap; `die` runs in the top-level shell (decide_reconcile is not called inside `$(...)`), so the exit 1 ends the script before any move. `guard_replay` behavior unchanged (1 -> exit 4, other -> exit 1 with the same message). The guard test row now fails only the third `--is-ancestor` call, so it reaches guard_replay.
- Ran `python3 -m unittest test_checkout` in tests/acceptance: 152 tests OK (~57 s).
- Invariants: none apply (no agents/commands/pipelines/references/templates/migrations/bot changes); "Merging stays gated" covers scripts/** and the diff adds no gh calls. LESSONS fail-closed rule: this change satisfies it.
- No open questions in PROJECT.md; the ticket has none. No GitHub issue in Source, so no Fixes/Refs line.

## Non-blocking notes
- None.
