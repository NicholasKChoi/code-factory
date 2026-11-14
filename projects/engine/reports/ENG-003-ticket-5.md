# ENG-003 ticket report 5 (re-spec 4)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-003-checkout-sh-task-fetch-remove.md

- Clone-config criterion: "set" is now `git -C <code repo> config --get <key>` at any scope. The "without" case strips both keys from the fixture's global gitconfig and the code repo's local config, then checks the clone's local `.git/config` has neither. The "with" case checks the clone's local `.git/config` holds the same values. Tagged `(respec 4)`.
- Invariants: added "State upgrades are never skipped", with a pointer to migration 005 in ENG-005.
- Appended `## Re-spec 4 - 2026-11-14`. Nothing else changed.
- Lint: `ticket-lint.py` printed no errors (exit 0).
- Open questions: none. Overlap: none.
