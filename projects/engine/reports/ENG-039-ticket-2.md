# ENG-039 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-039-stale-body-head-and-pass-change.md

## Summary

ENG-039, "Bind a stale-body file to its PR head and count it in the drive loop's change check". Chore, component commands, Milestone none, Risk high, about 55 lines (drive-loop.sh fingerprint, acceptance test cases, prose in agents/tech-lead.md step 3 and commands/manage.md Stale PR body, Auto-merge, Final summary, Fresh-session loop). No dependencies. I folded in all three blocking findings from ENG-039-spec-gate-1:

1. Head moved. The `needs-you:` line is logged once per file. The manager skips it when any run log of the project already holds an unresolved head-moved line for that PR and file. The line names the owner's way out: replace the PR body by hand, then delete the file. The manager's next check then closes the item. A later tech-lead update run also closes it under the existing rewrite closure. That run happens when the task is `tested` again with a tip that differs from the recorded head (Batch gate step 1). Context now says why an update run does not happen on its own after a rebase or a babysitter fix.
2. Unverified assumptions now list two more things. First, GitHub renders the top HTML-comment line invisibly and keeps it in the body. Second, the line does not change the Merge risk read or the step 5/6 whole-body rewrite. Scope and criterion 4 say the comment line is not part of the Merge risk or Review focus content, and that the comment has one fixed form.
3. Every closure appends a line in one fixed form, `resolved: PR #<n> <file>`. That covers retry success, merged or closed, a tech-lead rewrite, a superseding file, and the owner deleting the file. A stale-body `needs-you:` line is open until a later resolved line for that PR and file exists in any `$PROJECT_DIR/reports/run-*.md`. Open lines block Auto-merge and are listed under Needs you; resolved ones are not. Other `needs-you:` lines keep today's handling (out of scope).

Criteria 4, 6, 7 and 8 are tagged `(respec 1)`. A `## Re-spec 1 - 2026-11-15` section was added. ticket-lint passes with no output.

## Diagrams

One flowchart (read / act / record) for the Stale PR body retry and the drive-loop change check. It now includes the run-log lookup, the once-only head-moved line, the owner hand-patch path, and the resolved marker.

## Open questions

none

## Overlap

None found. No branch work exists for ENG-039 (graph row has no branch).
