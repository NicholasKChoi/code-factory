# ENG-199 ticket 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-199-ticket-stage-file-overlap-depends-on.md

## Summary

Re-spec of "Make a new standalone or docs ticket depend on every open task or PR that touches the same file" (Bug, scripts, ~150 LOC, Depends on ENG-194, Risk standard). I folded in both spec-gate-2 gaps:

- **stateVersion pin (untagged).** `tests/acceptance/test_pass_driver_migration.py` asserts the literal `stateVersion: 12` in `templates/REPO.md` at origin/main. Scope's Tests line no longer says that existing tests keep their assertions. It now says that a test pinning the template `stateVersion` to a literal is rewritten to the rule "equals the highest migration number". `tests/acceptance/test_task_clones_migration.py` already asserts that rule. Every other test keeps its assertions. I searched `tests/` for `stateVersion`, and this is the only literal pin. Criterion 9, the migration criterion, is tagged `(respec 1)` and now includes this.
- **hubFiles syntax and parser ([mechanical]).** The Scope bullet now says that `templates/REPO.md` declares `hubFiles: []` in the same entry syntax as `criticalPaths`. The script reuses `read_critical_paths` from `scripts/ticket-lint.py`, generalized to take the field name, instead of a copy. The `criticalPaths` behavior and the `tests/acceptance/test_ticket_lint_spec.py` assertions stay as they are. I added criterion 4 `(respec 1)`, which covers how `hubFiles` is parsed.
- **Spec-gate note 1.** Criterion 7 `(respec 1)` now names `tests/acceptance/test_allow_coverage.py` for the allow-rule half. The prompt and doc half is still checked by review.

The diagram is unchanged: the component flowchart. Open questions: none. Overlap: none new. Spec-gate note 2, about ENG-194's `sibling-overlap` still warning on hub files, is not folded in. The ticket keeps that lint unchanged, and changing it is ENG-194's surface.

## Lint

`ticket-lint.py --graph --spec`: 0 errors, 1 warning. The `review-only` warning on criterion 7 stands. The part a reviewer checks is the prose of the pipeline prompts and `docs/guide.md`, which no test can run. The runnable part, the allow rule, is now proven by `test_allow_coverage.py`.

The ticket is `standard`, so I did not run the self-check; spec-gate runs it. Searches for items 2, 11 and 17:
- `tests/` for `stateVersion`: one literal pin, now in Scope.
- `tests/` for `criticalPaths`/`read_critical_paths`: `test_ticket_lint_spec.py`, now in Scope.
- Docs and allow sites: unchanged from spec-gate-2, which confirmed them.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-199-ticket-stage-file-overlap-depends-on.md
risk: standard
questions: 0
