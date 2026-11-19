# ENG-111 ticket report 7 (re-spec 2)

- File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-111-board-lock-state-dir.md
- Mode: re-spec, from reports/ENG-111-implementer-6.md

## Summary

ENG-111 "Key the board lock in the per-user state dir, not TMPDIR" is a Bug in the bot component. Risk is high and the estimate is about 15 business-logic lines. It has no dependencies. The ticket was wrong because Re-spec 1 added the rule that `locked` raises with no fallback, but kept the blanket rule that "existing tests keep their assertions". I did not check that rule against `tests/acceptance/test_control.py` `FileTest.test_unwritable_state_dir_exits_1_naming_the_step_after_filing`. That test needs filing to succeed in the same unusable state dir, which the no-fallback rule makes impossible. I confirmed at origin/main that `control.py:file_item` calls `intake.add`, which takes the board lock, before it reaches `write_request`. I also confirmed that `control.py:drive` takes no board lock before `write_request`, so for `drive` the `create state dir for drive request` step still holds.

Changes, all tagged (respec 2):
- Scope:
  - Carves out that one test. Its new assertions are: exit 1, stderr names `append to BACKLOG.md`, BACKLOG.md byte-for-byte unchanged, no traceback. The test is renamed to fit.
  - Scopes rewording the existing CHANGELOG Unreleased entry so the `create state dir for drive request` step is claimed only for `drive`.
- Acceptance:
  - The existing-tests criterion now names the exception.
  - A new criterion for the `control.py file` failure behavior and its test.
  - A new criterion for the CHANGELOG wording. It is a doc-only check with no count, and it matches the base today.
- Appended `## Re-spec 2 - 2026-11-18`.

The branch work at 0ad74ae stands. Only the acceptance test and the CHANGELOG entry are left to do.

## Diagrams

None. "No diagram required" is unchanged.

## Open questions

none

## Overlap

none

## Lint

`ticket-lint.py --graph --spec origin/main`: exit 0, no errors or warnings. This is a high-risk ticket, so spec-gate runs the checklist.
