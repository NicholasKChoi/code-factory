# ENG-058 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-058-handoff-filing-order-in-final-summary.md

Summary: Bug, component commands, standalone, no dependencies, about 8 lines of prose in commands/manage.md (Final summary and Handoffs). The base (origin/main 918c29d) Final summary has seven ordered steps and none files handoff items. Handoffs files them as board writes, but the set of items is the message's Needs you list. The ticket places the filing after step 3 (message built) and before the `ended` line and the state commit. It stays drive-pass and questionBoard-true only, skips items already open, and logs an `issue:` for a failed filing. It also covers the other statements of the mode-end order. Prompt-only, so a base-reading criterion replaces the regression test.

Diagrams: none (one-line "no diagram required").
Open questions: none.
Overlap: ENG-052 is already in origin/main. Its ticket file also carries an open Rework 1 about the lock-release sentence, but origin/main already has the replaced text, so no conflict.
Lint: ticket-lint.py passed with no output.
Judgment call: I put the filing before `ended` (not between `ended` and the commit) so `ended` stays the last log line.
