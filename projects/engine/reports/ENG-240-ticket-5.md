# ENG-240 ticket report 5 (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-240-mutation-record-check.md

## Summary

"Check the mutation record against mutation-items.sh before review sees it" is still a standalone Chore (Milestone `none`), component scripts, risk standard, about 140 LOC. The dependencies are unchanged. This round folds in the one gap from `reports/ENG-240-spec-gate-4.md` and its note about `agents/review.md`.

## Findings folded in

- **Acceptance-test items gap.** `check` gains a repeatable `--skip-item <file:line>`. It removes the listed item with exactly that `file:line` from the set of items that need a row. A skip that names no listed item is ignored. In `agents/review.md`, review passes one `--skip-item` for each listed item that belongs to a test an earlier acceptance-test report names as its own. This keeps the existing rule that acceptance-test checks those tests' record itself. The `--skip-item` rule is also added to the usage line, the problem rule and the header-comment requirement.
- **Delta-range note.** In `agents/review.md`, the instruction to run the listing on the delta range, where the newest report must hold the delta's rows, is removed. The prose must now say that `check` always runs on the full ticket range against every implementer report.
- **New and changed criteria.**
  - New `(respec 2)` criterion: a skipped item with no row is not reported, and an unnamed item with no row still is. A skip for line 1 of a file does not skip the item at line 12, since the match is exact.
  - The prose-site criterion is retagged `(respec 2)`. It now requires `--skip-item` and the full-range run in review.md.

Searches: the review paragraph (`agents/review.md` lines 96-110 at `origin/main`) is the only place that applies the acceptance-test exclusion and the delta-range rule to the implementer's record. `agents/acceptance-test.md` stays out of scope.

Lint: `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with no output.

Diagrams: none (single component, outside the core control loop).
Open questions: none.
Overlap: none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-240-mutation-record-check.md
risk: standard
questions: 0
