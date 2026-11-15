# ENG-028 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-028-init-warn-automerge-no-ci.md

Summary: Bug, component commands, Milestone none, Priority low, Risk low, about 10 lines of prose in commands/init.md plus doc fixes and a CHANGELOG entry. No dependencies. When the owner enables autoMerge (non-empty maxMergeRisk) with requireChecks true and init finds no CI, init warns that PRs never auto-merge (gh pr checks exits non-zero with no checks, so ci-wait.sh never exits 0) and offers requireChecks false. It does not change the value without an answer. The warning appears in the Confirm reply. The CI detection matches the one used for the babysit default. Out of scope: the requireChecks default, manage.md and ci-wait.sh behavior, and upgrade-time checks.

Diagrams: none (one-line statement used).
Open questions: none.
Overlap with existing tickets: none.
ticket-lint.py: passed with no output.
Search criteria, scratch checkouts: none used.
