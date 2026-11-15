# ENG-017 review 1

Verdict: APPROVE. Branch eng-017-graph-list-without-columns, tip 197727581863a128be316f09fa547c5c5815635d.

## Blocking findings
none

## Acceptance criteria
1. Bare `list` exits 0 and prints ids only: pass. `scripts/graph.sh:30-31` packs `args` only when `$# > 0`, so awk gets `na = split("", a, "\037") - 1 = -1` and the column loops do not run. `test_list_without_columns_prints_ids` has no decorator and asserts `"T-1\n"`. The implementer's mutation check shows it fails at the base with `unknown column: `.
2. Output with columns is unchanged: pass. The packing for one or more arguments is the same `printf`, and `get`/`archive` (which shift their id away, so `$#` is 0) never read `na` or `a`.
3. Unknown column on `list`: pass. The `"unknown column on list"` subtest asserts `unknown column: nope` in stderr, still asserts a non-zero exit and an unchanged graph. The implementer's mutation (message without the column name) failed it.
4. CHANGELOG: pass. The expected-failure sentence is dropped and an Unreleased entry for the fix is added. Its claim holds per the test.
5. INVARIANTS: none touched (no Paths match: scripts/graph.sh is not under templates, migrations, agents, commands, pipelines, references, or bot). Holds.

## Lint
`bash -n`, `py_compile`, and `shellcheck -S warning scripts/*.sh migrations/*.sh` are clean.

## Review bot, conventions, correctness
- No `reviewBot` block in REPO.md, so section 3 was skipped.
- The change is minimal and in place. It matches the style of the nearby `[[ ]] ||` guard lines in graph.sh. The test follows the table and subTest style already in the file. No Doc claims fail.
- `na` is -1 for zero arguments. This is harmless because every loop uses `i <= na`, but it relies on that. This is a non-blocking note.
- No LESSONS entry or checklist item was violated. REPO.md has no review checklist section visible, so none was applied.

## Coverage
Reviewed the full diff (graph.sh, test_graph.py, CHANGELOG.md). I ran no acceptance tests, per the gate rules. No UI is involved.
