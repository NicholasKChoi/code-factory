# ENG-200 review 6

Branch eng-200-lint-bad-path-argument, tip 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e, base origin/main (not stacked; ENG-194 is integrated). This is a full review of Rework 1 after review 4. Scratch: worktrees/review-eng-200-lint-bad-path-argument.

## Required fixes from review 4

All eight items landed:

- The header text at scripts/ticket-lint.py:8-10 is the dictated text, verbatim.
- `assertNotIn("Traceback", ...)` is deleted from `assert_rejected`.
- Rows for :32, :33, :34, :59, :63 and :64 are in ENG-200-implementer-5.md. These are the old :32/:33/:34/:60/:64/:65; deleting the old line 35 shifted the later lines up by one. Each row uses the dictated break and fails on its own line.

## Blocking findings

1. tests/acceptance/test_ticket_lint_args.py:46-47 - test - The `--spec` subTest row of `test_flag_without_value` (`self.lint(self.ok, "--spec")`) has no failing break on record.
   - **What the record says.** The implementer-5 row says "`--spec` row: covered by the `:48` break below". That break (`nvSpec`, which makes `--spec` need one value: `i + 1 >= len(argv)`) does not fail this row. With argv `[ok, "--spec"]`, i is 1 and `2 >= 2` holds, so it still prints `--spec needs a value` and exits 2, and the row passes.
   - **Implementer-3 is no better.** Its `i + n > len(argv)` break also rejects this argv (`3 > 2`), so that record does not cover the row either.
   - **Rule broken.** The row's recorded failure belongs to another row (:48), which is a blocking `test` finding under the record rules. Nothing on record shows this claimed case (criterion 3, "a test covers each value-taking flag", for `--spec` with no values) can fail.
   - **Direction.** In the `mutate-eng-200` scratch, change the guard at scripts/ticket-lint.py:549 from `if i + n >= len(argv):` to `if n == 1 and i + n >= len(argv):`. With `ok --spec`, `vals["--spec"]` becomes `[]`, `spec` becomes `()` and then `None`, and the valid ticket lints clean. The exit goes from 2 to 0, so :31 fails (`0 != 2`) inside the `flag=--spec` subTest at :47.
     - Precondition: `self.ok` lints clean with exit 0, as :59 asserts.
     - The `--graph`, `--invariants` and `--repo-md` rows are unaffected.
     - Add the row and drop the "covered by" claim. No test or code change is needed.

## Acceptance criteria

1. **Missing ticket path: pass.** Exit 2, one stderr line naming the path, no traceback, and the test fails at base. `test_missing_ticket_path` covers it. The base record (implementer-3, verified in review 4) shows `1 != 2` on the returncode assertion, with the `FileNotFoundError` traceback.
   - :32, :33 and :34 now each have their own break.
   - "No traceback" is covered by :31 (an uncaught error exits 1) and by :33 (a printed traceback is at least three lines).
2. **Missing `--graph`, `--invariants` or `--repo-md` file: pass.** The `test_missing_flag_file` rows cover each flag, and each flag has its own skip-check break. I probed it: `--graph /nope` prints `ticket-lint: /nope: No such file or directory (--graph)` and exits 2.
3. **Flag with no value: pass on the code.** The `i + n >= len(argv)` guard at :549 is correct for n = 1 and n = 2, and I probed `x.md --spec` and `/nope.md --graph`, both exit 2 with one line. The `--spec` no-value row lacks a recorded break (finding 1).
4. **One bad argument among several lints nothing: pass.** Every check at :563-567 runs before any `lint` or `read_graph` call. The `first52` and `stdout32` breaks fail :31 and :32.
5. **Non-UTF-8 ticket path: pass.** Exits 2 and names the path. `test_non_utf8_ticket` covers it, with the `utf56` break.
6. **Valid invocation, directory, and non-ticket file keep their results: pass.** The lint loop after the checks is unchanged. :59, :60, :63 and :64 each have their own break. I also probed `templates/ticket.md` (exit 0) and `README.md` (section errors on stdout).
7. **Pre-existing lint tests keep their assertions: pass.** The diff adds only `test_ticket_lint_args.py` and edits no existing test.
8. **No INVARIANTS.md regressions: pass.**

Bug record: the regression test fails at base bb628173 on the returncode assertion, with the `FileNotFoundError` traceback in the message (implementer-3). The fix lands at the cause the ticket names: argument handling in `main`.

## Mutation record check

- `mutation-items.sh` on origin/main at tip 989f0f42 gives `at 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e 722ddcf212081fb3` and lists 22 items. The hash matches the one quoted in implementer-5.
- There is no acceptance-test report for this ticket.
- Every item has a row, and each test item is covered through its rows:
  - `assert_rejected` callers fail at :31-34 by way of the caller line.
  - :36/:39/:44/:50/:54/:58 are covered through their assertions.
- The one gap is the `--spec` subTest row inside :46/:47 (finding 1).

## Invariants touched

- **Merging stays gated** (Paths `scripts/**`): **holds**. No gh call was added, and the script stays read-only.
- Rules agree across agents, State upgrades are never skipped, No owner answer is lost, and Plugin paths stay portable are not touched, because no path matches. No REPO.md field or state format changes.
- **Callers** are `scripts/run-pass.py:857-865,912-915,1139-1142`, agents/spec-gate.md:38, agents/ticket.md:279 and commands/manage.md:805,919,987.
  - They branch only on zero versus non-zero.
  - run-pass shows `(stdout or stderr)` first line, so exit 2 now gives it the one-line reason instead of the first traceback line.

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Non-blocking notes

- **scripts/ticket-lint.py:8.** "With no path it prints this help to stderr" does not hold when there is no path and a flag is also bad (`ticket-lint.py --graph /nope` prints the one-line reason). The next sentence covers that case, and both exit 2, so no caller is affected. The text was dictated by review 4.
- **run-pass.py:865,915,1142.** These prefix the handoff with `ticket-lint: `, and the script's stderr line starts with `ticket-lint: ` too. The handoff reads `ticket-lint: ticket-lint: /x: No such file or directory`. This is cosmetic.
- **Carried from review 4, still true:**
  - `unreadable` accepts any openable non-directory, so `/dev/null` passes and a FIFO would block.
  - The `ticket-lint:` prefix differs from siblings' `<name>.py:` (scripts/control.py:329, scripts/verdict.py:462).
  - A bad `.md` inside a directory argument still raises a traceback, which is out of scope and a BACKLOG candidate.
- **Empty flag value.** `--invariants ""` now exits 2. At base, the empty value was falsy and `find_state_file` fell back to the state-dir file. No caller passes an empty value.

## Coverage

- **Reviewed in full:** `scripts/ticket-lint.py` (header, `unreadable` and `main`) and `tests/acceptance/test_ticket_lint_args.py`.
- **Compared against:**
  - tests/acceptance/test_ticket_lint_invariants.py:89-104 (setUp, `write` and `lint` helpers, subTest tables) and test_ticket_lint_siblings.py:1-41 (`TICKET` import, `SCRIPT`, helper layout); the new file matches both.
  - The exemplar tests/acceptance/test_lock.py, and fixture.py `ScratchCase`.
- **Records:** checked against ENG-200-implementer-3.md and ENG-200-implementer-5.md.
- **Commands run:**
  - `commands.lint` gave rc 0. Only py_compile is relevant here; no shell files changed.
  - I probed exit codes and messages directly.
  - I ran no acceptance tests and no mutations.
- **Commit messages:** clean, with no ids or factory pointers.
- **UI inspection:** not applicable, because there is no browser UI and `commands.preview` is empty.
- **REPO.md Review checklist:** I applied Every diff and Scripts. The usage header matches the parsing and exit codes. There are no git commands, no destructive steps, and no systemd or bot use.
- **spec-checklist:** I applied Contracts, Scope, Naming and the Merging-stays-gated item. No Key surface or open question is involved.
- **LSP:** not available.
- **LESSONS:** I checked the scripts/** and tests/acceptance/** entries, and neither is implicated.

## Required fixes

- [ ] tests/acceptance/test_ticket_lint_args.py:47 - Record a failing break for the `--spec` subTest row of `test_flag_without_value`, replacing the "covered by the :48 break" claim (that break still rejects `ok --spec`). Break: change scripts/ticket-lint.py:549 `if i + n >= len(argv):` to `if n == 1 and i + n >= len(argv):`. `ok --spec` then goes from exit 2 to exit 0, and :31 fails (`0 != 2`) in the `flag=--spec` subTest.

## Verdict
verdict: REQUEST_CHANGES
tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
text-only: no
