# ENG-052 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-052-state-commit-after-final-summary-writes.md

Summary: Bug, component commands, Milestone none, Priority low, Risk standard, about 10 lines of prose in
commands/manage.md (Run log, Final summary, Commits, Files phase text, drive pass end). No dependencies.
Cause: Run log says to commit at the `ended` line while the closing board check and the Final summary's
stale-body sweep write state after it, so a `resolved:` line stays uncommitted. The fix states one place for
the mode-end commit: after the last state write, before `$L release`. Criteria cover the placement, a base
reading (prose-only bug), consistency across end-of-mode statements, unchanged Read-only and no-PR-number
rules, and a CHANGELOG entry.

Diagrams: none (single-component, no diagram required).
Open questions: none. Overlap: none with open tickets (ENG-048 is the source of the sweep, already integrated).
Lint: ticket-lint.py passed. No scratch checkout used. BACKLOG.md and the graph untouched.
