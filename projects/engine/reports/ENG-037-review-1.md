# ENG-037 review 1

Verdict: REQUEST CHANGES. Tip 9f1c83d. Full review against origin/main. Type Chore, prose only.

## Blocking findings

1. agents/review.md:94-97 - contract (text) - Criterion 1 requires each of the four statements to carry (a), (b) and (c).
   The review.md statement has (a) and (c). It lacks (b): it never says the criterion names a concrete
   input scenario and the behavior the corrected prose must produce for it. Without (b) the check "base
   prose already gives the right behavior" has no stated reference. Direction: in the Bug bullet, replace
   "the record is instead the scenario, the base prose quoted" with "the criterion names a concrete input
   scenario and the behavior the corrected prose must produce for it, and the record is instead that
   scenario, the base prose quoted". Facts that must survive: Context says prose only; base prose quoted
   with file and base SHA; changed prose quoted; a missing record or base prose that already gives the
   right behavior is a `test` finding; a Bug with runnable code still needs the failing test.

2. agents/implementer.md:78-82 and :120-121 - contract (text) - The implementer statement has (a) and (b)
   and quotes the base prose (c, first half). It never says review treats a missing or non-discriminating
   record as a `test` finding. Criterion 1 requires all three in each of the four places. Direction: append to
   the report-list line, "...and the changed prose quoted; review files a `test` finding for a missing record
   or base prose that already gives the right behavior." Keep the existing facts: scenario, base prose with
   file and base SHA, changed prose, `git show <base>:<path>`, no `regress-<id>` checkout, `needs_spec`
   when the base prose is already right.

## Spec gaps

None.

## Acceptance criteria

1. Four-place statement with (a)(b)(c) - FAIL (see findings 1 and 2). templates/ticket.md and agents/ticket.md
   carry all three.
2. Runnable code still needs a regression test - PASS. Stated in all four files.
3. RCA bullet takes the prose-only alternative - PASS (agents/ticket.md:56-58).
4. review.md Bug names `test` for a missing and for a non-discriminating reading - PASS.
5. implementer: no `regress-<id>` checkout and `git show <base>:<path>`; manage.md row reworded - PASS
   (implementer.md:78-82; manage.md:469).
6. No doc states every Bug needs a base-failing test without exception - PASS. I grepped
   README, docs, pipelines, commands, references and agents; the only hits are the edited places.
   CHANGELOG.md:239 is history.
7. Pre-existing tests unchanged - PASS (no test files touched). Lint: the `bash -n` loop passed. I did not run
   the full `commands.lint` (py_compile and shellcheck) or `commands.unit`; the diff touches only .md files.
8. CHANGELOG entry - PASS.
9. No INVARIANTS regressions - the "Rules agree across agents" invariant holds once findings 1 and 2 are fixed.
   Today the statements differ on (b) and (c).

Chore check: no behavior for runnable-code Bugs changes, no test assertion changed. Holds.

## Bot reconciliation

REPO.md has no reviewBot block (the head of REPO.md showed none). Skipped.

## Non-blocking notes

- templates/ticket.md:55-62: the comment is followed by a doubled blank line before `## Open questions`.
  Remove one.

## Coverage

Reviewed all 5 changed prose files plus CHANGELOG.md. No UI. Scratch checkout removal follows this report.
