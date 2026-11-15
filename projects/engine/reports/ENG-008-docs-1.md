# ENG-008 docs report 1

Ticket: ENG-008. Branch: eng-008-document-managers-and-footer-hook. Tip: b26a5fbeea2a41d65f419bc5cd3dece8e2c3ef00 (on origin/main 6420584; ENG-007 already merged).
Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-008-document-managers-and-footer-hook

## Docs touched
- README.md: Quick start gains a `/code-factory:managers` line.
- docs/guide.md: same Quick start line; new subsection "Manager locks and the footer label" before "Answering questions from Discord".
- commands/manage.md: Manager lock section, one sentence (prose only).
- CHANGELOG.md: one line under Unreleased.

## Doc claims
- "which managers run now, on any repo": commands/managers.md description; `lock.sh status` with no argument lists all projects (scripts/lock.sh, status branch).
- "One manager runs per project. `scripts/lock.sh` holds a lease lock ... acquire, phase, release, status, renew, end": lock.sh header and usage line.
- "`/code-factory:manage` takes the lock in every mode but `status`, and `drive-loop.sh` holds it across its passes": commands/manage.md Manager lock section; lock.sh header (drive-loop owner shared by every pass).
- Row fields (slug, repo, kind interactive or drive, mode, phase, started, time since update): commands/managers.md; lock fields in lock.sh acquire.
- "Locks whose lease lapsed are left out": lock.sh `status` prints only `live(lock)`; managers.md.
- "An idle session still holds its lock until the session ends": managers.md; hooks/register.ts poll renews every interval regardless of activity.
- Takeover "tell the next manage run that the other manager is gone; it then acquires with --force": managers.md, manage.md HELD bullet.
- "adds a label to the prompt footer's mode list": hooks/register.ts `ui.render` on `SessionMode`, appends to `modes`.
- "appears only in a repo that has a code-factory state dir, including one that init creates mid-session": register.ts `locate` re-checked each poll while `repo === undefined`; label null otherwise.
- "`◇ factory: idle` ... or `◆ factory:` followed by each running manager's slug, mode, phase, and age, for this repo only": register.ts `IDLE`, `RUNNING`, `mine` filter on `l.repo === repo`, parts built from slug/mode/phase/age.
- "It polls": `$.clock.every(POLL_MS, poll)`.
- "renews this session's manager locks and ends them when the session ends": register.ts poll runs `lock.sh renew`, `session.end` runs `lock.sh end`.
- "When the plugin's hooks are not loaded, locks lapse after their lease and `lock.sh` warns": lock.sh `lapsed_warning` (interactive kind, on acquire and phase by the owner).
- manage.md: "the prompt-footer label from the plugin's hook and `/code-factory:managers` show it": register.ts, managers.md.
- No durations or poll intervals in the added README/guide text (grep over added lines found none).

## Removed claims
- manage.md "the Claude Code status line ... show it": the display is the hook's footer label (hooks/register.ts), not a status line; replaced.

## CONTEXT.md Design docs rows
None to add or change (no doc moved or renamed).

## Checks
- commands.lint: passed (exit 0).
- codegen: none configured. Links: I added no links.
- `git diff --name-only origin/main`: CHANGELOG.md, README.md, commands/manage.md, docs/guide.md only.
- docs/guide.md Developing section and commands/managers.md: no contradiction found, unchanged.

## Out-of-scope findings
None.

Status: needs_review
