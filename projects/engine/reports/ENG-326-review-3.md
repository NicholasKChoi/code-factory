# ENG-326 review report

- Ticket: ENG-326 (Docs, risk low)
- Branch: eng-326-guide-cloud-session-trial-lessons
- Base: origin/main
- Tip reviewed: 7545a44514869037e200eb76c6cda72af900a5da

## Blocking findings

none

## Acceptance criteria

1. **pass** - `docs/guide.md:437-438` says to type approvals in the manager's session and to approve a change to `REPO.md` or other settings there, because auto mode can deny an approval relayed from another session.
2. **pass** - `docs/guide.md:439-442` covers the denial, merging on GitHub (ready for review first if draft), running `run` again, and a stack from the bottom up. Checked against the code:
   - `scripts/reconcile.py` `run` sets a merged tracked PR's row to `integrated` and removes its `openPRs` entry.
   - It prints `rebase-above` only when the merged PR's base is the base branch.
   - `scripts/rebases.py` `start`, caller `reconcile`, retargets the lowest child to the base branch. This supports "merge the next one once the run has moved it onto the base branch".
   - `agents/tech-lead.md` step 4 bases a stacked PR on its dependency branch, so `children_of`, which looks for direct dependents, finds the next PR.
3. **pass** - `docs/guide.md:443-445` says cloud sessions run as root and that a `## Tooling gaps` line must state that condition. `references/common.md` "Tests" allows a skip on such a line, and `agents/acceptance-test.md` "Run" blocks on an unstated cause.
4. **pass** - `git diff --stat origin/main...HEAD` shows only `docs/guide.md`, 9 added lines.
5. **pass** - No INVARIANTS.md regressions:
   - Rules agree across agents: holds. The new text agrees with `references/manage/prs.md` (denied `merge.py` call), `commands/manage.md` "Denied call" and `run` step 0, and `references/common.md` "Tests".
   - Merging stays gated: holds. The text adds no factory path that opens, un-drafts or merges a PR; the manual merge is the owner's.
   - Plugin paths stay portable: not touched.

Two statements rest on the ticket's unverified assumptions, which no code here can confirm: what auto mode can deny, and that a cloud session runs as root. The guide words the auto mode ones as "can deny". That GitHub will not merge a draft underlies "marking it ready for review first".

## Checks

- Lint: `commands.lint` passes (run from a script file through `run-command.py`); shellcheck not found, skipped. `git diff --check` is clean.
- Review bot: none configured (`REPO.md` has no `reviewBot` block).
- UI inspection: not applicable (`commands.preview` is empty; Markdown only).
- Mutation check: not applicable (Docs ticket, no tests).
- Conventions: the three bullets follow the section's existing bold-lead bullet style. The commit message has no ticket ids or PR numbers.
- Review checklist, every diff: no `REPO.md` field or state format change, no plugin path reference. The engine prompt, script, bot and hook sections do not match `docs/guide.md`.

## Bot reconciliation

none

## Non-blocking notes

- `docs/guide.md:443` "For such a skip to pass, add a line" gives the `## Tooling gaps` route only. `references/common.md` "Tests" also allows a skip when no factory config can provide what the test waits for. The sentence matches the ticket's criterion and gives a sufficient step, so no change is asked for.

## Coverage

Reviewed `docs/guide.md` (the changed section, and a search of the guide and `README.md` for conflicting statements about cloud sessions, drafts and root), against the code and prompt files named above. Nothing left unreviewed.

## Verdict

verdict: APPROVE
tip: 7545a44514869037e200eb76c6cda72af900a5da
