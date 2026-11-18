# ENG-086 ticket 5 (re-spec 1)

- Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-086-stale-body-path-by-script.md
- Mode: re-spec from review 4 (NEEDS_SPEC); branch eng-086-stale-body-path-by-script at 3b22d63, base main. Lint: exit 0, no output.

## Decision (spec gap 1)

When tech-lead reports a failed rewrite with no saved file (the `next.sh` call failed), the manager logs a PR-keyed stale-body line that uses the literal record key `unsaved` where the other kinds have `<file>`:
`needs-you: PR #<n> body rewrite unsaved (next.sh exit <code>): <owner action>`, closed by `resolved: PR #<n> unsaved (<rewritten | superseded | merged | closed | replaced by owner>)`.
The existing open rule and once-per-file rule apply to it with `unsaved` as the file. So it stays open across run logs, goes under Needs you, and blocks Auto-merge through the existing "no `needs-you:` line is open" condition (decline class `gate`). Auto-merge policy is unchanged. The run-log sweep for deleted files must skip `unsaved` lines, or it would close them as `deleted by owner` right away. I found this case myself; the review did not list it.

## Changes to the ticket

- Scope: the tech-lead text fix is now exactly "The saved file's first line is". The tech-lead report also covers the not-saved case (review non-blocking note, line 105). Scope adds the manage.md Batch gate rules: logging the line in step 4, the line and closing-line forms, the closures, the open and once-per-file rules, the sweep skip, and fixes to the sentences that become untrue ("The file, not a run-log line, is the record", "Tech-lead saves one when a body rewrite fails"). It also adds required-text test rows in `TECH_LEAD_REQUIRED` and in a `## Batch gate` manage.md table. The existing moved-text tests cover these rows.
- Criteria tagged (respec 1): the head-sentence text, the not-saved report case, the unsaved-line scenario with test rows, no manage.md sentence saying a file is always left, and the CHANGELOG entry covering the record.
- Invariants: added "Merging stays gated". Risk stays standard because manage.md is not in criticalPaths. LOC estimate 15 -> 40.
- Diagram: added a flowchart, since the change crosses components (tech-lead -> manager -> run logs -> Auto-merge).
- Appended `## Re-spec 1 - 2026-11-17`. Commit 3b22d63 still stands.

## Open questions

none

## Overlap

None found. `scripts/drive-loop.sh` work detection (it globs stale-body files) is explicitly out of scope.
