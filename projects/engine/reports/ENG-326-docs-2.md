# ENG-326 docs report

- Ticket: ENG-326
- Branch: eng-326-guide-cloud-session-trial-lessons
- Tip: 7545a44514869037e200eb76c6cda72af900a5da (committed, not pushed)
- Checkout: /home/user/code-factory/.claude/code-factory/worktrees/eng-326-guide-cloud-session-trial-lessons

## Docs touched

- `docs/guide.md`, "Running in a Claude Code cloud session": three new bullets (approvals, denied merge, root skips), 9 lines.

## Doc claims

1. "**Type approvals in the manager's session.** Approve a change to `REPO.md` or other settings there, because auto mode can deny an approval relayed from another session."
   - Claude Code behavior from the trial (owner report, ticket Scope 1). No code here implements it, so it is an unverified assumption.
2. "**A denied merge is yours to make.** Auto mode can deny the manager's merge."
   - `references/manage/prs.md`, the paragraph on a denied `merge.py` or `checks-evidence.py` call (merging stops and the owner gets a handoff); `commands/manage.md` "Denied call". That auto mode is what denies it is the ticket's unverified assumption.
3. "Merge the PR on GitHub, marking it ready for review first if it is still a draft,"
   - A denied `merge.py run` leaves the merge to the owner (same paragraph). That GitHub does not merge a draft is the ticket's unverified assumption.
4. "then run `/code-factory:manage <slug> run` again, which records the merge."
   - `commands/manage.md` `run` step 0 calls `scripts/reconcile.py` `run`, which sets a merged tracked PR's row to `integrated` and removes its `openPRs` entry.
5. "Merge a stack from the bottom up, one PR per run: merge the next one once the run has moved it onto the base branch."
   - `scripts/reconcile.py` `run` prints `rebase-above` only when the merged PR's base is the base branch. `scripts/rebases.py` then retargets the lowest child to the base branch (header and `start`), and its bookkeeping repairs stack bases.
   - "one PR per run" is narrower than the ticket's "bottom up". A child merged by hand before it is retargeted can land in the lower branch, which `commands/manage.md` `run` step 0 (`integrated` row) sends to Needs you.
6. "**Tests that skip as root skip here.** Cloud sessions run as root."
   - Ticket unverified assumption; `REPO.md` `## Tooling gaps` records the same for this repo.
7. "For such a skip to pass, add a line under `REPO.md` `## Tooling gaps` that names the missing prerequisite (a non-root user) and states that those tests skip as root."
   - `references/common.md` "Tests" (when a skip is allowed); `agents/acceptance-test.md` "Run" (a skip with an unstated cause is a BLOCKER).
   - The ticket's "only when" is left out: `common.md` also allows a skip when no factory config can provide what the test waits for.

## Removed claims

none

## CONTEXT.md Design docs rows

none

## Checks

- Lint: not run. `commands.lint` has no Markdown, link, or docs-build check, and the diff touches none of the paths CLAUDE.md requires the load-budget and allow-coverage tests for.
- Codegen: none configured.
- Links: none added or moved. `git diff --check` is clean, and only `docs/guide.md` differs from `origin/main`.
- Own-commit check: skipped, as the branch had no `origin/<branch>` ref.

## Out-of-scope findings

none

## Verdict

verdict: needs_review
tip: 7545a44514869037e200eb76c6cda72af900a5da
