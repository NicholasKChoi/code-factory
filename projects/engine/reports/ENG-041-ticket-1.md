# ENG-041 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-041-stale-body-retry-failed-log-once.md
Branch to use: eng-041-stale-body-retry-failed-log-once

Summary: Bug, component commands, Milestone none, Priority low, Risk standard (adjacent invariants: Rules agree across agents; Merging stays gated). About 8 lines of prose in commands/manage.md Stale PR body, no code. Depends on none. On merge none.

Root cause: in the "Equal" bullet, the failed-retry `needs-you: PR #<n> body retry failed ...` line has no once-per-file condition. The head-moved bullet has one (no open line in any run log, per the Open rule). The file stays after a failed retry, so every check point retries, fails, and logs again. Searched agents/, pipelines/, docs/guide.md: no other statement of the retry-failed logging rule.

Criteria: retry-failed line logged once per PR and file; both bullets share one stated condition; a failure after a `resolved:` line logs anew; file still kept and still blocks Auto-merge; no other doc says "every attempt"; CHANGELOG entry; no invariant regressions. No criterion runs a command, so none was run. Prompt text is untested by any harness.

Diagrams: none (single-component, no diagram required). Open questions: none. Overlap: none with open tickets. The adjacent BACKLOG item about `resolved:` lines for owner-deleted files is excluded in Out of scope. Lint: ticket-lint.py printed no errors. No scratch checkout was made.
