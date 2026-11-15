# ENG-027: Close the source GitHub issue when the fix merges

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: standard
- **Risk**: standard
- **Invariants**: Rules agree across agents (agents/**, pipelines/**); State upgrades are never skipped (templates/** is touched, but no field or file format changes)
- **Unverified assumptions**: GitHub closes the issue a merged PR body names with `Fixes #<n>` when the PR targets the default branch and the issue is in the PR's repo
- **LOC estimate**: 20 (prompt text in agents/tech-lead.md, agents/ticket.md, templates/ticket.md; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub #46; discovery standalone 2026-11-15

## Context

Issues the discovery scanner turns into tickets stay open after the fix merges (#27 after the ticket that fixed it, #28 after M1). Two gaps cause it: `agents/tech-lead.md` "PR body" has no closing reference, so no PR body carries `Fixes #<n>`; and nothing makes the issue number reach tech-lead, because a ticket's `Source` is free text and the backlog item's issue number is dropped unless the ticket author copies it (ENG-007 did, by hand, as `GitHub issue #27`). Existing tests and gates cannot catch this: all of it is prompt text no script reads.

## Scope

- `agents/ticket.md`: when the item, bug report, or RCA the ticket comes from names a GitHub issue of the code repo, the ticket's `Source` carries it as `GitHub issue #<n>`, also when `Source` otherwise holds an RCA path or a design section (pipelines/debug.md CONFIRMED passes the RCA path as Source).
- `templates/ticket.md`: the `Source` field states that convention, in the template's existing comment style. No header field is added or renamed, so no migration or `ticket-lint.py` change.
- `agents/tech-lead.md`, "PR body": for each ticket in the PR whose `Source` names `GitHub issue #<n>`, the PR body gets a closing line `Fixes #<n>` (in the `## Summary` section, or as its own line the template shows). A ticket with no issue adds nothing. For an update task the body is regenerated whole, so the line is regenerated too. Tech-lead reads each ticket's `Source` from `$PROJECT_DIR/tickets/`. The PR body keeps the shipped-artifact rules: no ticket id, no process history.
- Docs that become untrue: the "PR body" template block in `agents/tech-lead.md` (no closing line shown) and the ticket template's `Source` comment. Grep `agents/`, `commands/manage.md`, `pipelines/` for other statements of what the PR body or `Source` holds and make them agree. Add a line to `CHANGELOG.md` under `## Unreleased`.
- Check against `references/common.md`: `Fixes #<n>` is an issue number, not a PR number, so the commit-message rule does not apply; the line goes in the PR body only, never a commit message.

**Out of scope:** closing issues by script or from the manager after merge (reconcile); issues in a repo other than `REPO.md` `repo`; closing milestone-level issues that no single ticket's `Source` names; closing already-merged tickets' issues (#27, #28 are closed by the owner); changing `ticket-lint.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/tech-lead.md` says that a ticket whose `Source` names `GitHub issue #<n>` puts `Fixes #<n>` in its PR body, that a ticket without an issue adds none, and that an update PR's regenerated body keeps the line (read the prompt text; no test harness covers prompts).
- [ ] `agents/ticket.md` and the `Source` comment in `templates/ticket.md` state the same `GitHub issue #<n>` form, including when `Source` is an RCA path.
- [ ] No doc under `agents/`, `commands/`, `pipelines/`, or `templates/` describes the PR body or the ticket `Source` in a way that contradicts the new rule; the PR description lists the greps run.
- [ ] No ticket-id or process wording appears in the text tech-lead writes into a PR body.
- [ ] `python3 scripts/ticket-lint.py` still passes on an existing ticket whose `Source` uses the form (for example ENG-007).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: A milestone ticket's PR is stacked on a dependency branch, and GitHub closes an issue only on a merge into the default branch (the stack retargets to it as each base merges). Is `Fixes #<n>` on every ticket naming the issue acceptable, so the issue closes when the first such PR merges even if sibling tickets for it are still open, or should only the last ticket carry it?
