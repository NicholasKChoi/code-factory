# ENG-035 implementer report 1

- Branch: eng-035-close-issue-discarded-sibling, tip 27aa2e90a8b0658e86d9f1d3d68e5b23578bfe4c
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-035-close-issue-discarded-sibling

## Files
- agents/tech-lead.md: PR body Issue line now leaves `discarded`/`superseded` tickets out of the set, names where status is read (graph row via `graph.sh get`, else `ARCHIVE.md` row read directly), treats no-row tickets as live, treats a dropped ticket like one naming no issue (no line, never `Fixes`, its dependence ignored) while chains still run through it. "whatever its status" removed.
- CHANGELOG.md: Unreleased entry.

## Tests / stages
Prompt-text only; no unit tests. Lint/build not run (no code changed; the lint command covers scripts only).
Grep for `whatever` in agents/, commands/, pipelines/, references/: remaining hits (agents/ticket.md:87, commands/manage.md:493) are unrelated to issue-ticket counting. No other statement of the issue-set rule found (grep `GitHub issue`).

## Doc claims
- tech-lead.md Issue line: "A ticket with a row in neither is live and stays in the set" and the chain rule; both restate ticket Scope, no code backs them (prompt text).
- `get` does not read ARCHIVE.md: taken from the ticket Context, not re-verified in scripts/graph.sh.

## Notes
Mutation checks, pinned outputs, bug regression test: n/a (no code). Invariant "Rules agree across agents": grep found no conflicting statement. Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
