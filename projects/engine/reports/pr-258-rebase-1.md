# PR 258 rebase onto main (691e430)

New head: 8513004f34b35424e068525abe64231b57c72d1e (was 2d5781f), force-pushed with lease. 8 commits over main (7 own plus 1 fixup).

Conflicts, all in the first commit:
- commands/manage.md: kept main's `run, drive, babysit, merge` wording plus this PR's followup= paragraph.
- templates/REPO.md, tests/acceptance/test_pass_driver_migration.py: took main's version (stateVersion 14 and the max-migration check).

Judgment-free fix on top: main added migrations 013-hub-files and 014-required-checks, so this PR's 013-board-followup.sh collided. Renamed it to 015-board-followup.sh, updated its test, and bumped stateVersion to 15. A migration number is mechanical, not behavior.

Verification: bash -n and shellcheck -S warning clean on the migration. tests/acceptance board_followup_migration, board_followup_cli and pass_driver_migration: 15 OK. bot unit tests: 147 OK (56 skipped).

PR base remains main. No children. Footer was not touched (standalone PR).
