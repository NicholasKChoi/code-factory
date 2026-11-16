# ENG-037 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-037-bug-prose-only-regression-substitute.md

## Summary

ENG-037, "Say what replaces the regression test for a Bug fixed in prompt prose only". Type: Chore. Component: templates. Size: about 30 lines of prose and no code. Depends on: none. The re-spec folds in spec-gate-1 gaps 1-5, checked against origin/main:

1. Scope now covers the agents/ticket.md RCA bullet ("A criterion names the test the RCA says must fail before the fix"). A prose-only Bug that comes from an RCA follows the same prose-only rule. This has its own criterion.
2. Scope and a criterion now say that a prose-only Bug creates no `regress-<id>` scratch checkout and reads the base with `git show <base>:<path>` (agents/implementer.md, the step "On a Bug ticket, also run the regression test"). commands/manage.md is in Scope to reword the scratch-table row `implementer (Bug regression check)`, so the row applies only when a regression test runs.
3. The first criterion is replaced. Each of the four statements must now carry three elements: (a) Context says the change is prose only; (b) the criterion names a concrete scenario and the behavior the corrected prose must produce; (c) the report quotes the base prose with its file and the base SHA plus the changed prose, and review files a `test` finding when that record is missing or does not discriminate.
4. The review criterion now names `test` explicitly. This matches agents/review.md, By ticket Type, Bug.
5. Context now has a "Why Chore" line: no new requirement on any ticket that can have a regression test, and no change to any command, script, or format. It only fills a case the gates leave undefined today.

Criteria cover: the rule in all 4 files, with the 3 elements in each; Bugs with runnable code keep their regression test; the RCA bullet; the `test` finding; skipping the scratch checkout and using `git show`, plus the manage.md row; the doc search; tests and lint; CHANGELOG; invariants. Changed criteria are tagged `(respec 1)`, and a `## Re-spec 1 - 2026-11-15` section was added. ticket-lint.py passes with no errors.

## Diagrams

None needed. It is a single-component prose change outside the control loop.

## Open questions

None.

## Overlap

No overlap with other tickets was found. No ENG-037 branch exists, so no existing branch work is affected.

## Notes

- One process slip: I made the first ticket edit (the LOC estimate and the Context line) with an inline `python3` heredoc instead of the Edit tool. The result is correct. All later edits used Edit.
