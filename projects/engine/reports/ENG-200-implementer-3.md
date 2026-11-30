# ENG-200 implementer report 3

Ticket ENG-200, branch eng-200-lint-bad-path-argument, tip b7ee53a546772348649fe8ca7f3b813a02c33d33
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-200-lint-bad-path-argument (base origin/main bb628173, created fresh, so no own-commit check)

## Files
- scripts/ticket-lint.py: `main` parses flags with a missing-value check, then validates every ticket path and flag file (`unreadable`) before reading the graph or linting. A bad argument prints one stderr line and exits 2. Header docstring states exit 2 covers it.
- tests/acceptance/test_ticket_lint_args.py: new, 6 tests on ScratchCase (imports TICKET from test_ticket_lint_invariants).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_ticket*.py'`: 41 pass (includes the 6 new). Single-file command for the new spec: `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_args.py` passes.
- `commands.unit` (bot/tests): 113 run, OK, 36 skipped (no discord.py locally).
- Full acceptance suite not run (acceptance-test's job). No pre-existing test edited.
- Invariants encoded: bad argument means exit 2, one stderr line naming it, no traceback, no stdout; one bad argument among several lints nothing; valid file, directory, and non-ticket file (exit 1, section errors) unchanged.

## Doc claims
- scripts/ticket-lint.py header: "Exit 2 is usage: no path, a flag without its value, or an argument that is not a readable UTF-8 file (a ticket path may also be a directory); it prints one stderr line and no lint output." True per `main` and `unreadable`. Not covered: a `--spec` repo/ref value is not file-checked, and a bad `.md` inside a given directory still crashes (see out-of-scope).

## Bug regression
Base bb628173 in scratch regress-eng-200 (removed after). Command: `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_args.py`. Failures include `test_missing_ticket_path`: `AssertionError: 1 != 2 : Traceback ...`; also `test_non_utf8_ticket`, `test_flag_without_value` for each flag, `test_missing_flag_file` for --graph and --invariants. For --repo-md at base the exit was `0 != 2` (the file is only read under --spec, so it never crashed).

## Mutation checks
Run in scratch `mutate-eng-200` (removed; committed state, stdlib only, so no provisioning). tree-record of the task checkout before and after: hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f, empty status, identical. Scratch reset with `git diff --exit-code` after the run (clean).

| item | break in scripts/ticket-lint.py | failing test line |
|---|---|---|
| test_missing_ticket_path (:38) | drop path checks | test_ticket_lint_args.py:38 via assert_rejected :31 |
| test_missing_flag_file rows --graph/--invariants/--repo-md (:43) | `checks = []` for flags | :43 via :31, each of the three rows |
| test_flag_without_value rows (:48) and --spec one value (:49) | `i + n > len(argv)`; `--spec` count 2 to 1 | :48 rows; :49 |
| test_one_bad_argument_lints_nothing (:53) | check only `paths[:1]` | :53 via :31 |
| test_non_utf8_ticket (:57) | `except UnicodeDecodeError: return None` | :57 via :31 |
| test_valid_inputs (:61 directory) | disallow directories | :61 |
| rejected-alternative (exit 1 not 2) | `return 1` on bad arg | :43 rows via :31 |

Gaps in these checks: the helper lines 32-35 and test lines 60, 64, 65 were not individually broken, and the reported failing line for helper assertions is the shared :31 (returncode) in every break, so lines 32 to 35 are not shown to fail alone. Treat assertions 32 to 35 and 60/64/65 as unproven.

## Build, lint
No codegen/build. Lint: `python3 -m py_compile bot/*.py scripts/*.py tests/acceptance/*.py` ok; shell checks not relevant (no shell changed).

## Invariants
Merging stays gated: untouched. Script stays read-only.

## Out-of-scope findings
- A bad `.md` inside a directory argument, or an unreadable sibling opened by `sibling_overlap` / `find_state_file`, still raises a traceback; the ticket checks only the arguments.

## Verdict
verdict: needs_review
tip: b7ee53a546772348649fe8ca7f3b813a02c33d33
