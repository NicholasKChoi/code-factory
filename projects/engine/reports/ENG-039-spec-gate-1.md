# ENG-039 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main: scripts/drive-loop.sh, tests/acceptance/test_drive_loop.py, commands/manage.md (Stale PR body, Auto-merge, Fresh-session loop), agents/tech-lead.md step 3, CHANGELOG.md. The names and quotes the ticket uses match the code: the fingerprint inputs, the `*-rca.md` glob, the three-input sentence in Fresh-session loop, and the stub's `changed` key. The checks that passed are listed at the end.

## Gaps

1. Scope / Batch gate "Stale PR body" (head-moved branch) - no way out is defined for the head-moved case, and the log rule is not bounded.
   - The file stays "as the open item" and the manager logs a `needs-you:` line. The item is checked at three points: tech-lead return, each Batch gate entry, and each Auto-merge consideration.
   - As written, the line is logged again at every point and every pass, which is noise in the run log and in Needs you.
   - Nothing says how the owner finishes it. Options are patching the body by hand and deleting the file, re-running tech-lead, or something else. The head-moved line can never be "resolved by a successful retry". The only closures the ticket lists are a tech-lead rewrite or a merge or close. Without a stated route the PR stays blocked from auto-merge indefinitely, and the implementer will invent the route.
   - Fix: say the head-moved `needs-you:` line is logged once per file, with a skip when the current run log already holds one for that PR and file. State what the owner does: either patches the body and deletes the file, which closes the item, or tech-lead is re-run for the PR, which then falls under the existing "later tech-lead rewrite" closure. Name one of these, or both, and say which task state re-runs tech-lead.

2. Unverified assumptions - the HTML-comment happy path is not listed.
   - Scope relies on GitHub rendering `<!-- sha -->` invisibly when the file is PATCHed as the body.
   - It also relies on the comment surviving in the PR body and not breaking tech-lead step 5/6 handling, namely the Merge risk read in Auto-merge and the stack-footer regeneration. That is not stated either.
   - Fix: add both to `Unverified assumptions`. State in tech-lead.md that the comment line is not part of the Merge risk or Review focus content, so the Merge risk parse is unaffected.

3. Acceptance criteria - the resolution criterion is partly unobservable.
   - Criterion 6 depends on a "resolving log line", but its required content is only "names the PR and the file".
   - Fix: state the rule. A `needs-you:` line is open unless a later line in any run log for the same PR resolves it. Name a fixed marker, for example a line starting `resolved: PR #<n>`, so the Needs you summary and Auto-merge can match it mechanically. The run log is append-only, so say how the manager finds lines in earlier run logs: all `reports/run-*.md` for the project, or only the current one. The Auto-merge condition "no `needs-you:` line is open" applies across sessions, so "current run log" alone is not enough.

## Notes

- The Risk of `high` is defensible because the change touches the Auto-merge gate. `scripts/drive-loop.sh` is not in `criticalPaths`.
- In the test case that deletes a stale-body file, the stub's step key must be able to delete a pre-created file. Setup, such as creating the file before the loop starts, is the implementer's choice.
- Passed: Scope files and sections exist. The invariants named fit (Merging stays gated; Rules agree across agents), and no INVARIANTS entry is contradicted. Diagram present. On merge is `none`. No open questions. No schema validation involved. No other open task removes or replaces this code.
- Docs: the docs/guide.md driveOnAnswer paragraph and the drive-loop.sh header (line 3) say "until a pass changes nothing", with no list. They need no edit.
