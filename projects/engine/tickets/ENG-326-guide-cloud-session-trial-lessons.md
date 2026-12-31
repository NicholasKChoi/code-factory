# ENG-326: Document the first cloud trial's lessons in the guide

- **Type**: Docs
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable (the lint matches them on files Scope only reads; only `docs/guide.md` changes)
- **Unverified assumptions**: Claude Code auto mode can deny an edit of `REPO.md` or other settings when the approval is relayed from another session; auto mode can deny the manager's merge call; a Claude Code cloud session runs commands as root; GitHub does not merge a draft PR until it is marked ready for review
- **LOC estimate**: 10 (prose lines in `docs/guide.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md `(docs)` item on running the manager in a Claude Code cloud session (owner via session, 2026-12-31)

## Context

The first cloud trial hit three things that the guide's cloud section does not mention: a denied relayed approval, a denied merge, and tests that skip because the session runs as root. At `origin/main` (f8758be), `docs/guide.md` states none of the three.

## Scope

`docs/guide.md`, section "Running in a Claude Code cloud session" only. Add the three claims below, briefly, in the style of the section's existing bullets. No code, prompt, or template changes.

1. **Approvals.** Approve a change to `REPO.md` or other settings by typing the approval in the manager's own session, because auto mode can deny an approval relayed from another session. This is Claude Code behavior seen in the trial (owner report); no code here implements it, so word it as "can deny".
2. **Denied merge.** Auto mode can deny the manager's merge. The owner then merges the PR on GitHub (marking it ready for review first if it is still a draft; a stack from the bottom up) and runs `/code-factory:manage <slug> run` again, which records the merge.
   - Code described: `references/manage/prs.md`, the paragraph on a denied `merge.py` or `checks-evidence.py` call; `commands/manage.md` "Denied call"; `scripts/reconcile.py` `run`, which marks a merged tracked PR's row `integrated` and reports the PRs above it to rebase. `reconcile.py` does that for whichever branch the PR was merged into, but reports PRs to rebase only for a merge into the base branch, hence bottom up.
3. **Root.** Cloud sessions run as root, so a test that skips as root is skipped there. The factory accepts that skip only when `REPO.md` `## Tooling gaps` has a line naming the missing prerequisite and the condition; the reader adds that line.
   - Code described: `references/common.md` "Tests" (when a skip is allowed); `agents/acceptance-test.md`, where a skip with an unstated cause is a BLOCKER.

Already covered and not to be repeated: the guide's introduction states that the factory merges only with `REPO.md` `autoMerge`. No existing guide or README statement becomes untrue.

**Out of scope:** changes to how denials or skips are handled; `templates/REPO.md`; `README.md`; other guide sections.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The cloud session section of the guide says to approve a change to `REPO.md` or other settings by typing it in the manager's own session, and gives the reason: auto mode can deny an approval relayed from another session.
- [ ] The same section says auto mode can deny the manager's merge, and that the reader then merges the PR on GitHub (ready for review first if draft, a stack bottom up) and runs the manager again, which records the merge; review reads this against `scripts/reconcile.py` `run`.
- [ ] The same section says cloud sessions run as root and that a test which skips as root needs a line under `REPO.md` `## Tooling gaps` stating that condition; review reads this against `references/common.md` "Tests".
- [ ] Only `docs/guide.md` changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none
