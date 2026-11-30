# ENG-200: Make ticket-lint report an unreadable argument instead of crashing with a traceback

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 30 (argument checks in `main` of `scripts/ticket-lint.py`, a usage note in its header)
- **Depends on**: ENG-194
- **On merge**: none
- **Source**: BACKLOG follow-up of ENG-194

## Context

`python3 scripts/ticket-lint.py --graph /dev/null .claude` ends in a `FileNotFoundError` traceback when the path does not exist, and the same happens for a missing `--graph`, `--invariants`, or `--repo-md` file; a flag with no value ends in a bare `StopIteration`. A caller (an agent or the manager) then sees a Python stack instead of a one-line reason and cannot tell a bad argument from a lint error.

### Cause

`main` in `scripts/ticket-lint.py` passes each path straight to `lint` (`open(path)`), and each flag value to `read_graph` or on to `read_invariants`/`read_critical_paths` (`open(...)`), and reads flag values with a bare `next(it)`. Nothing checks that a path exists or that a flag has its value, and a non-ticket path that does exist (a file with no sections) already lints as ordinary errors, so only the missing and unreadable cases crash. The acceptance tests (`tests/acceptance/test_ticket_lint_spec.py`, `test_ticket_lint_invariants.py`) always pass paths they just wrote, so no test reaches the failure. The same defect shape sits at each `open` fed by an argument.

Docs: `scripts/ticket-lint.py` (module docstring, Usage and exit codes)

## Scope

- `scripts/ticket-lint.py` `main`: before linting anything, check every argument it reads. A path argument that is neither a file nor a directory, a `--graph`, `--invariants`, or `--repo-md` value that is not a readable file, and a flag given without its value each print one line to stderr naming the flag or path and the reason, and exit 2 (the existing usage exit code), with no traceback and no lint output. A file that cannot be decoded as text is treated the same way, naming the path. Examples of the sites: `read_graph`, `lint`, the `--invariants` and `--repo-md` readers, the `next(it)` calls.
- The header docstring of `scripts/ticket-lint.py`: state that exit 2 also covers an unreadable argument. No other doc names this behavior (searched the agent, command, pipeline, reference, and docs files and README.md; the callers only run the script).
- Tests: new cases in a new `tests/acceptance/test_ticket_lint_args.py` on `ScratchCase`, following `tests/acceptance/test_ticket_lint_invariants.py`. Every existing lint test keeps its assertions.
- This ticket edits the same file as ENG-194 (the header and `lint`'s neighbors), so it depends on it.

**Out of scope:** changing what a file that exists but is not a ticket reports (it keeps its ordinary lint errors); the `--spec` repo/ref arguments (a failing git call there is reported by the existing `missing_at` path); changing any lint rule.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A ticket path that does not exist exits 2, prints a single stderr line naming that path, and prints no traceback. A test covers it; at the base it exits 1 with a `FileNotFoundError` traceback, so it fails there.
- [ ] A missing `--graph`, `--invariants`, or `--repo-md` file exits 2 with one stderr line naming the flag or path and no traceback. A test covers each flag.
- [ ] A flag as the last argument with no value exits 2 with one stderr line naming the flag and no traceback. A test covers each value-taking flag.
- [ ] One bad argument among several (a valid ticket plus a missing path) lints nothing and exits 2: no lint output for the valid ticket. A test covers it.
- [ ] A file that is not valid UTF-8 text given as a ticket path exits 2 naming the path, no traceback.
- [ ] A valid invocation, a directory of tickets, and an existing non-ticket file keep their exit codes and output. A test covers a non-ticket file still reporting section errors with exit 1.
- [ ] Pre-existing lint tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-29 (review)

Source: reports/ENG-200-review-4.md; bounced tip: b7ee53a546772348649fe8ca7f3b813a02c33d33

### Findings

- scripts/ticket-lint.py:8-9 header says every exit 2 prints one stderr line; no-path prints the help text.
- tests/acceptance/test_ticket_lint_args.py:32-35,60,64,65: assertions with no recorded failing break; :35 cannot fail alone.

### Required fixes


- [x] scripts/ticket-lint.py:8 - (text) Replace the header text from "Exit 2 is usage:" through "no lint output." (lines 8-9) with exactly:
  "Exit 2 is usage. With no path it prints this help to stderr. A flag without its value, or a
  ticket path or --graph, --invariants, or --repo-md value that is not a readable UTF-8 file (a ticket
  path may also be a directory), prints one stderr line and no lint output."
- [x] tests/acceptance/test_ticket_lint_args.py:32 - Record a failing break on :32. Per-path check inside the lint loop instead of before it (drop `("path", p)` from `checks`, and return 2 in the loop on `unreadable(p, True)` before `lint(p)`). `test_one_bad_argument_lints_nothing` stdout goes from empty to the bad file's section errors.
- [x] tests/acceptance/test_ticket_lint_args.py:33 - Record a failing break on :33. Print a second stderr line in the reject path (ticket-lint.py:566); the line count goes from 1 to 2.
- [x] tests/acceptance/test_ticket_lint_args.py:34 - Record a failing break on :34. Drop `{arg}` from the `unreadable` messages (ticket-lint.py:531,533); stderr no longer names the path.
- [x] tests/acceptance/test_ticket_lint_args.py:60 - Record a failing break on :60. Make `unreadable` reject every non-directory path; `lint(self.ok)` goes from exit 0 to 2.
- [x] tests/acceptance/test_ticket_lint_args.py:64 - Record a failing break on :64. Make `unreadable` reject a readable file with no `## ` heading; `notes.md` goes from exit 1 to 2.
- [x] tests/acceptance/test_ticket_lint_args.py:65 - Record a failing break on :65. Send `Report` output to stderr; the exit stays 1 and stdout loses `: section:`.
- [x] tests/acceptance/test_ticket_lint_args.py:35 - Delete `self.assertNotIn("Traceback", done.stderr)`. It cannot fail on its own: an uncaught traceback fails :31 (exit 1), and a printed one fails :33 (three or more lines).


## Rework 2 - 2026-11-29 (review)

Source: reports/ENG-200-review-6.md; passed tips: none; bounced tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e

### Findings

- tests/acceptance/test_ticket_lint_args.py:46-47: the `--spec` subTest of `test_flag_without_value` has no break on record that fails it.

### Required fixes

- [ ] tests/acceptance/test_ticket_lint_args.py:47 - Record a failing break for the `--spec` subTest row of `test_flag_without_value`, replacing the "covered by the :48 break" claim (that break still rejects `ok --spec`). Break: change scripts/ticket-lint.py:549 `if i + n >= len(argv):` to `if n == 1 and i + n >= len(argv):`. `ok --spec` then goes from exit 2 to exit 0, and :31 fails (`0 != 2`) in the `flag=--spec` subTest.
