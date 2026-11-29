# ENG-200 spec-gate report 2

Lint (`ticket-lint.py --graph ... --spec ... origin/main`): exit 0, no errors or warnings.

## Checks

- Grounded scope: `scripts/ticket-lint.py` `main`, `read_graph`, `lint`, `read_invariants`, `read_critical_paths` exist at origin/main and at the ENG-194 tip. Every one `open()`s an argument path, and `main` uses bare `next(it)`. `tests/acceptance/test_ticket_lint_invariants.py` exists. `test_ticket_lint_args.py` is new.
- Criteria are all test-observable. None pins a stale number. Callers (`scripts/run-pass.py` lines 857 and 912) treat any nonzero exit as an error and read stdout, then stderr, for the first line. Exit 2 with a stderr line fits them, and no existing test depends on the change.
- Depends on ENG-194 is stated and correct: the same file, and `main` is identical at both tips. Risk standard: the script is not a criticalPath.
- Docs: only the script header names the exit codes. A grep of agents, commands, references, pipelines and docs found no other statement.
- No exception clauses added to any rule. No throwaway overlap: ENG-199 and ENG-201 touch other files.

## Notes (non-blocking)

- The Context example `--graph /dev/null .claude` does not crash. /dev/null is a readable file and `.claude` is an existing directory. A nonexistent path would be a truer example.
- `--spec` takes two values, so "each value-taking flag" should include `--spec` with zero values and with one value. The implementer will likely cover both.
- A non-UTF-8 `.md` inside a directory argument, and an implicitly found INVARIANTS.md or REPO.md, are covered by "every argument it reads" only loosely. Treating them the same way is the natural reading.

## Verdict
verdict: READY
