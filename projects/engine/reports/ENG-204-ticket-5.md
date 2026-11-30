# ENG-204 ticket report 5 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-204-mutation-items-nested-repo-stderr.md

Folded in the [mechanical] gap from spec-gate-4. Criterion 3 now names an unreadable untracked non-test file (for example `notes.txt` at the top level) as the case that prints `skipped <path>: unreadable` and exits 0. An unreadable test file keeps exiting 1 and is out of scope. It also notes that the test must make the read fail in a way that works as root, or skip. The criterion is tagged `(respec 2)`, and `## Re-spec 2` is appended. I kept the `Docs:` line, because a Bug requires it and lint passes. Scope already says no doc changes. ticket-lint printed no errors or warnings.

No diagrams, no open questions, no overlap with other tickets.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-204-mutation-items-nested-repo-stderr.md
risk: standard
questions: 0
