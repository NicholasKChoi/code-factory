# ENG-200 review 4

Branch eng-200-lint-bad-path-argument, tip b7ee53a546772348649fe8ca7f3b813a02c33d33, base origin/main (ENG-194 is integrated, so not stacked). Full review (first review of this ticket). Scratch: worktrees/review-eng-200-lint-bad-path-argument.

## Blocking findings

1. scripts/ticket-lint.py:8-9 - contract (text) - The new header sentence "Exit 2 is usage: no path, a flag without its value, or an argument that is not a readable UTF-8 file (a ticket path may also be a directory); it prints one stderr line and no lint output." is contradicted by the code in two places. (a) With no path, `main` (ticket-lint.py:569-571) prints the whole `__doc__` to stderr, about 50 lines, not one line (I ran `python3 scripts/ticket-lint.py` and got the full help, exit 2). (b) "an argument" covers every argument, but the `--spec <code repo> <ref>` values are never checked (`checks` at :561 skips `--spec`, as the ticket's Out of scope intends), so the sentence claims more than the code does. Callers and agents read this header as the usage contract (REPO.md Review checklist, Scripts). Direction: replace lines 8-9 (from "Exit 2 is usage" through "no lint output.") with exactly:
   "Exit 2 is usage. With no path it prints this help to stderr. A flag without its value, or a
   ticket path or --graph, --invariants, or --repo-md value that is not a readable UTF-8 file (a ticket
   path may also be a directory), prints one stderr line and no lint output."
   The replacement keeps these facts: exit 2 is usage; no path is a usage exit; a flag without its value is a usage exit; a value that is not a readable UTF-8 file is a usage exit; a ticket path may be a directory; one stderr line; no lint output. It changes only the two defects: the one-line claim no longer covers the no-path case, and "an argument" becomes the arguments that are actually checked. Checked against the code: `--graph` with no value prints `ticket-lint: --graph needs a value` (one line, exit 2); `--graph /nope x.md` prints `ticket-lint: /nope: No such file or directory (--graph)` (one line, exit 2); `--invariants /tmp` prints `ticket-lint: /tmp: Is a directory (--invariants)` (exit 2).

2. tests/acceptance/test_ticket_lint_args.py:32,33,34,60,64,65 - test - `mutation-items.sh` lists these assertions as items, and none of them has a row in the only implementer record (ENG-200-implementer-3.md, Mutation checks). The report says so itself: every helper break failed at :31, and :60/:64/:65 were never broken. Without those rows nothing shows the "no lint output" (:32), "one stderr line" (:33), and "names the argument" (:34) parts of criteria 1-5, or the "keep their results" parts of criterion 6, can fail. Direction: in the `mutate-eng-200` scratch, run one break per assertion that fails on that line, and add each as a row:
   - :32 - the rejected alternative to criterion 4 ("lints nothing" versus linting up to the bad argument). Drop `("path", p)` from `checks` at ticket-lint.py:562, and in the lint loop (:574) return 2 with the `unreadable` message when `unreadable(p, True)` is set before linting `p`. With `test_one_bad_argument_lints_nothing` (bad file first, then the missing one), the returncode is 2 and stderr has one line, but stdout goes from empty to the bad file's section errors, so :32 fails.
   - :33 - in the reject path at :566, also print a second stderr line (for example `print("see --help", file=sys.stderr)`). The line count goes from 1 to 2.
   - :34 - in `unreadable` (:533), return `e.strerror` without `{arg}`. `test_missing_ticket_path` stderr goes from naming the path to `ticket-lint: No such file or directory`.
   - :60 - make `unreadable` return a reason for every non-directory path. `lint(self.ok)` goes from exit 0 to exit 2.
   - :64 - make `unreadable` reject a readable file that has no `## ` heading, which is the out-of-scope alternative the ticket rejects. `notes.md` goes from exit 1 to exit 2.
   - :65 - make `Report` print its lines to stderr instead of stdout. The exit stays 1, and stdout goes from holding `: section:` to empty.

3. tests/acceptance/test_ticket_lint_args.py:35 - test - `assertNotIn("Traceback", done.stderr)` cannot fail on its own. An uncaught exception exits 1 and fails :31 first. A caught exception that prints a traceback and exits 2 prints at least three lines and fails :33 first, because a Python traceback is always a header, at least one frame, and the exception line. No break can reach :35 (common.md Tests: an assertion no break can fail is deleted). Direction: delete line 35. Criteria 1-5's "no traceback" stays covered by :31 (exit 2, not the crash's 1) and :33 (one line).

## Acceptance criteria

1. Missing ticket path: exit 2, one stderr line naming it, no traceback, fails at base: **pass**. Covered by `test_missing_ticket_path`. The base-run record shows `AssertionError: 1 != 2 : Traceback ...` on the returncode assertion. The one-line and naming assertions have no failing break on record (finding 2).
2. Missing `--graph`/`--invariants`/`--repo-md` file: **pass**. Covered by the `test_missing_flag_file` subTest rows. At base, `--repo-md` exited 0 rather than crashing (it is only read under `--spec`), and the row still fails there.
3. Flag with no value, exit 2 naming the flag: **pass**. The `i + n >= len(argv)` bound at ticket-lint.py:549 is correct for n = 1 and n = 2. `test_flag_without_value` covers all four flags plus `--spec repo`.
4. One bad argument among several lints nothing: **pass** on the code (every check at :563-567 runs before any `lint`). The test uses a ticket that has errors instead of a valid one, which is stronger, because a valid ticket would print nothing even if it were linted. Its key assertion (:32) has no failing break on record (finding 2).
5. Non-UTF-8 ticket path exits 2 naming it: **pass**. Covered by `test_non_utf8_ticket`.
6. Valid invocation, directory, and non-ticket file keep their exit codes and output: **pass**. The lint path after the checks is unchanged. `test_valid_inputs_keep_their_results` covers it, but :60/:64/:65 have no failing break on record (finding 2).
7. Pre-existing lint tests keep their assertions: **pass**. The diff only adds `test_ticket_lint_args.py` and edits no existing test.
8. No INVARIANTS.md regressions: **pass**.

Bug record: the regression test fails at base bb628173 on the returncode assertion with the `FileNotFoundError` traceback in the message. The fix lands at the cause the ticket names (`main` argument handling).

## Invariants touched

- Merging stays gated (Paths `scripts/**`): **holds**. The diff adds no gh call, and the script stays read-only.
- Rules agree across agents, State upgrades are never skipped, Plugin paths stay portable: their paths are not touched. No REPO.md field or state format changes.
- The callers of ticket-lint (`scripts/run-pass.py:857,912,1139`, spec-gate.md, ticket.md, manage.md) branch only on zero versus non-zero and show the first stdout or stderr line. Exit 2 with one stderr line now gives them a readable reason where they used to get the first traceback line.

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Non-blocking notes

- ticket-lint.py:525-529: `unreadable` accepts any openable non-directory, so a char device such as `/dev/null` passes as a ticket path, and a FIFO would block on `f.read()`. The ticket's Scope says "neither a file nor a directory", but its Context and criteria only cover missing and unreadable files, and the base behaves the same way. Low impact.
- ticket-lint.py:550,566: the message prefix is `ticket-lint:`, while sibling scripts use the file name with `.py` (`scripts/control.py:329` `control.py: ...`, `scripts/verdict.py:462` `verdict.py: unparsed: ...`). Minor.
- Each valid file is read twice, once by `unreadable` and again by `lint`. This is fine at ticket sizes.
- Out of scope, as the implementer noted: a non-UTF-8 or unreadable `.md` inside a directory argument, or a sibling opened by `sibling_overlap`/`find_state_file`, still raises a traceback. This is a BACKLOG follow-up candidate.

## Coverage

- Reviewed: `scripts/ticket-lint.py` (header and `main`/`unreadable` in full, the directory loop), `tests/acceptance/test_ticket_lint_args.py`. Compared against `tests/acceptance/test_ticket_lint_invariants.py` (layout, `SCRIPT`, `TICKET`), the `tests/acceptance/test_lock.py` exemplar, and the stderr conventions in `scripts/control.py:329` and `scripts/verdict.py:457-462`.
- `commands.lint`: clean (`bash -n`, `py_compile`; no shell files changed).
- `mutation-items.sh` on `origin/main`: 24 items. I checked them against the implementer-3 record, the only implementer report.
- Probed the script's exit codes and messages directly (no path, missing `--graph` file, `--graph` with no value, a directory as `--invariants`). I ran no acceptance tests.
- UI inspection: not applicable (no browser UI; `commands.preview` is empty).
- REPO.md Review checklist: I applied Every diff and Scripts. The script adds no git commands and no destructive steps, and it does not run under systemd or the bot. No LSP tool was available.
- spec-checklist: Contracts, Scope, Naming, and the Merging-stays-gated item. No Key surface or open question is involved.

## Required fixes

- [ ] scripts/ticket-lint.py:8 - (text) Replace the header text from "Exit 2 is usage:" through "no lint output." (lines 8-9) with exactly:
  "Exit 2 is usage. With no path it prints this help to stderr. A flag without its value, or a
  ticket path or --graph, --invariants, or --repo-md value that is not a readable UTF-8 file (a ticket
  path may also be a directory), prints one stderr line and no lint output."
- [ ] tests/acceptance/test_ticket_lint_args.py:32 - Record a failing break on :32. Per-path check inside the lint loop instead of before it (drop `("path", p)` from `checks`, and return 2 in the loop on `unreadable(p, True)` before `lint(p)`). `test_one_bad_argument_lints_nothing` stdout goes from empty to the bad file's section errors.
- [ ] tests/acceptance/test_ticket_lint_args.py:33 - Record a failing break on :33. Print a second stderr line in the reject path (ticket-lint.py:566); the line count goes from 1 to 2.
- [ ] tests/acceptance/test_ticket_lint_args.py:34 - Record a failing break on :34. Drop `{arg}` from the `unreadable` messages (ticket-lint.py:531,533); stderr no longer names the path.
- [ ] tests/acceptance/test_ticket_lint_args.py:60 - Record a failing break on :60. Make `unreadable` reject every non-directory path; `lint(self.ok)` goes from exit 0 to 2.
- [ ] tests/acceptance/test_ticket_lint_args.py:64 - Record a failing break on :64. Make `unreadable` reject a readable file with no `## ` heading; `notes.md` goes from exit 1 to 2.
- [ ] tests/acceptance/test_ticket_lint_args.py:65 - Record a failing break on :65. Send `Report` output to stderr; the exit stays 1 and stdout loses `: section:`.
- [ ] tests/acceptance/test_ticket_lint_args.py:35 - Delete `self.assertNotIn("Traceback", done.stderr)`. It cannot fail on its own: an uncaught traceback fails :31 (exit 1), and a printed one fails :33 (three or more lines).

## Verdict
verdict: REQUEST_CHANGES
tip: b7ee53a546772348649fe8ca7f3b813a02c33d33
text-only: no
