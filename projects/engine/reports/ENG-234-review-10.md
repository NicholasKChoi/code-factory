# ENG-234 review 10 (delta)

- Ticket: ENG-234 (Bug, risk high), standalone, base `origin/main` at `b191f7d`.
- Branch `eng-234-merge-retry-milestone-prs`, tip reviewed `cd96fba44606fa0e2944340d6214654203639359`.
- Delta mode: review-8 bounced tip `ea46bb42b5cbabc0102c1481cd9f72955c3f65e2`. This review checks only `git diff ea46bb4..cd96fba` against `## Rework 1` Required fixes, and that the delta touches nothing else.
- Scratch: `worktrees/review-eng-234-merge-retry-milestone-prs`.

## Blocking findings

None.

## Rework 1 Required fixes

1. `commands/manage.md:1485` (text): landed verbatim. The line now reads "Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass." It matches the review-8 replacement exactly. Every fact review-8 listed survives: no babysitter; no gate; step 4's agent launches are allowed; the scope is this pass. Step 1's reconcile launches are now allowed too.
2. `tests/acceptance/test_load_budget.py:8`: `MANAGE_LIMIT` changed from 175126 to 175132. `wc -c commands/manage.md` at the tip is 175132, and at base `origin/main` it is 175139. So the limit equals the file size and is still below the base size.

The delta is one commit (`cd96fba`). It touches only these two lines: one line in `manage.md` and one line in `test_load_budget.py`. Nothing else changed.

## Acceptance criteria

No criterion is tagged `(rework 1)`. These are the criteria the delta affects:

- 10 (manage.md statements): pass. Finding 1 of review-8 is resolved. The step 3 line now agrees with step 1 (the reconcile, which can launch the rebase agent) and with step 4 (the Rebases Auto-merge caller).
- 11 (byte budget): pass. 175132 <= 175139, and `MANAGE_LIMIT` equals the new size.
- 12 (no INVARIANTS.md regressions): pass. "Rules agree across agents" now holds at `manage.md:1485`.

All other criteria passed in review-8 and the delta does not touch them.

## Invariants touched

- Rules agree across agents: holds. The violation at `:1485` is fixed.
- Merging stays gated, Plugin paths stay portable, State upgrades are never skipped: the delta does not touch these.

## Mutation record

- `mutation-items.sh <scratch> origin/main` prints `at cd96fba... 7e17fbd279a38af5`. That equals the hash quoted in implementer-9.
- On the delta range (`ea46bb4`), the script prints only the `at` line, so the delta adds no items.
- The 41 full-range items have the same lines and text that review-8 checked against implementer-7's rows, so those rows still match.
- Test files across the branch: the only test change since the reviewed tip is the `MANAGE_LIMIT` constant. No test was deleted or weakened.
- Pre-existing test edit: `MANAGE_LIMIT`. It is allowed by Rework 1 fix 2 and by the ticket's byte-budget bullet, which implementer-9 names.

## Lint

`commands.lint` exits 0. That covers `bash -n`, `py_compile`, shellcheck, `test_allow_coverage` (19 OK), and `migration-check.sh`.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this step was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

None new. The notes from review-8 still stand as they were.

## Coverage

- Reviewed: the delta diff `ea46bb4..cd96fba` (`commands/manage.md` and `tests/acceptance/test_load_budget.py`), and the context of the open-PR pass at `manage.md:1480-1490`.
- Not run: `test_load_budget`, per instructions (no acceptance runs). I checked its condition by hand with `wc -c` against the constant. Implementer-9 records it passing.

## Verdict
verdict: APPROVE
tip: cd96fba44606fa0e2944340d6214654203639359
