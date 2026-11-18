# ENG-083 implementer-6 (Rework 1)

Branch eng-083-ticket-lint-invariants-none, tip ce4812bbc516b19fe92f56bfd67004bac163d285 (prior 25e0e27), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-083-ticket-lint-invariants-none. Status: needs_review.

Own-commit check skipped: the checkout had no origin/<branch> ref, and the tip was unchanged after checkout.sh.

## Files
- tests/acceptance/test_ticket_lint_invariants.py: new fixture entry `State scripts` with `Paths: s/*state*.sh`, removed `scripts/*state*.sh` from `Guarded dir`. GLOB_CASES rows now `s/foo-state.sh` and `s/state.sh` match; `s/foo.sh` and `s/sub/state.sh` no match.
- scripts/ticket-lint.py: `lint()` calls `blank_comments` instead of the inline regex (optional fix, done).

## Tests
- `python3 -m unittest test_ticket_lint_invariants` in tests/acceptance: 7 pass.
- Lint command's py_compile step and bot/tests: 74 pass, 21 skipped (discord.py absent). Shellcheck step not separately run; no shell files changed.

## Mutation checks (each undone)
- scripts/ticket-lint.py glob_regex `*` -> `[^/]+`: fails `s/foo-state.sh` and `s/state.sh`.
- `*` -> `.*`: fails `scripts/sub/x.sh` and `s/sub/state.sh`.
- `s/` globs replaced by `s/[^/]*\.sh`: fails `s/foo.sh`.

Note: undoing one mutation with `git checkout` also reverted the `blank_comments` edit. I re-applied it before committing, and the committed diff is 3 lines in ticket-lint.py.

## Doc claims
None added. No comments added.

## Other
No codegen or build configured. Nothing else touched. No out-of-scope findings.
