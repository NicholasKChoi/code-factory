# ENG-200 review 8 (delta, Rework 2)

Branch eng-200-lint-bad-path-argument, tip 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e, base origin/main (not stacked). This is a delta review of Rework 2 against the tip review 6 bounced, which is the same tip. Rework 2 added a mutation record in ENG-200-implementer-7.md and changed no file. Scratch: worktrees/review-eng-200-lint-bad-path-argument.

## Required fix from review 6

**Landed.** The fix asked for a failing break for the `--spec` subTest row of `test_flag_without_value` (test_ticket_lint_args.py:46-47).

- **Row recorded.** ENG-200-implementer-7.md replaces the "covered by the :48 break" entry with a row that uses the dictated break: `if i + n >= len(argv):` becomes `if n == 1 and i + n >= len(argv):`.
- **Line number.** The report cites line 550 where review 6 said 549. I checked the tip: line 549 is `n = flags[a]` and the guard is at 550. The implementer's line is correct, and it is the same break.
- **Failure location.** The recorded failure is test_ticket_lint_args.py:31 (`0 != 2`) in the `flag=--spec` subTest, called from :47. This is the item's own assertion path (`assert_rejected` line 31). It matches the trace review 6 gave: with argv `[ok, --spec]` the guard is skipped, `vals["--spec"]` is `[]`, and the valid ticket lints clean with exit 0.
- **No other change.** `git rev-parse HEAD` is 989f0f42, the same as the bounced tip, so the rework touches no code or test.

## Blocking findings

None.

## Acceptance criteria

1. Missing ticket path exits 2 with one line and no traceback, and fails at the base: **pass** (unchanged since review 6).
2. Missing `--graph`, `--invariants` or `--repo-md` file: **pass** (unchanged).
3. Flag with no value: **pass**. The `--spec` row now has its own recorded break, which was review 6's only gap.
4. One bad argument among several lints nothing: **pass** (unchanged).
5. Non-UTF-8 ticket path: **pass** (unchanged).
6. Valid invocation, directory, and non-ticket file keep their results: **pass** (unchanged).
7. Pre-existing lint tests keep their assertions: **pass**. No test file changed in the delta, and over the whole branch the diff adds only test_ticket_lint_args.py.
8. No INVARIANTS.md regressions: **pass**. "Merging stays gated" holds, and no code changed in the delta.

## Mutation record check

- **Hash.** `mutation-items.sh` over origin/main at 989f0f42 prints `at 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e 722ddcf212081fb3`, which is identical to the hash quoted in implementer-7.
- **Acceptance-test.** No acceptance-test report exists for this ticket.
- **Rows.** All 22 items have rows across ENG-200-implementer-5.md and implementer-7.md. Each row fails on its own item, and the `--spec` row gap is closed.

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. No code changed in the delta.

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Non-blocking notes

- The non-blocking notes from review 6 still apply: the "With no path" header wording, the doubled `ticket-lint: ` prefix in run-pass handoffs, `/dev/null` and FIFO acceptance, and the empty-value fallback change.

## Coverage

- **Delta:** empty (HEAD equals the bounced tip). I checked the implementer-7 record against the tip's scripts/ticket-lint.py:540-567 and tests/acceptance/test_ticket_lint_args.py:25-48.
- **Not run:** `commands.lint`, because no file changed since review 6 ran it with rc 0. I ran no tests and no mutations.
- **UI inspection:** not applicable, because there is no browser UI.

## Verdict
verdict: APPROVE
tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e
