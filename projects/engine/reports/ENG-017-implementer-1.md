# ENG-017 implementer report 1

- Branch eng-017-graph-list-without-columns, tip 197727581863a128be316f09fa547c5c5815635d
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-017-graph-list-without-columns

## Files
- scripts/graph.sh: `args` is packed only when `$# > 0`, so a bare `list` yields zero awk entries.
- tests/acceptance/test_graph.py: removed expectedFailure and its comment; "unknown column on list" case now asserts stderr contains `unknown column: nope`.
- CHANGELOG.md: dropped the expected-failure sentence; added Unreleased entry for the fix.

## Tests
- test_graph.py: 9 pass. bot unit suite: OK (18 skipped, discord.py absent).
- Invariants: bare list prints ids and exits 0; unknown column error names the column.

## Mutation checks (both undone)
- graph.sh args line made unconditional again: test_list_without_columns_prints_ids failed (`1 != 0 : unknown column: `).
- graph.sh:72 message changed to `unknown column`: the "unknown column on list" subtest failed (`'unknown column: nope' not found in 'unknown column\n'`).

## Lint
- bash -n, shellcheck -S warning on graph.sh, py_compile: clean. No build/codegen configured. Full acceptance suite not run (only test_graph.py).

## Doc claims
- CHANGELOG: "`graph.sh <file> list` with no columns prints the ids and exits 0; it used to fail with `unknown column: `." True per test_list_without_columns_prints_ids. Usage header already says `[col ...]`; no other doc describes list differently.

## Out-of-scope findings
none. Unverified assumptions added: none.

Status: needs_review
