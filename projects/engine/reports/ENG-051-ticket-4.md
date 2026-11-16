# ENG-051 ticket report 4 (Re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-051-auto-upgrade-state-in-manager-pass.md

Summary: "Apply pending unattended state migrations in a manager pass" (Chore, commands, Milestone none, Risk high, ~140 LOC, no dependencies). Resolved spec-gate-3's one gap. The `blocked: state upgrade required` stop now happens after the manager lock is taken, and `commands/upgrade.md` step 1 refuses to run under a live lock on this repo, so a held lock would block the owner from running the upgrade. The ticket now says that such a pass runs `lock.sh release $PROJECT_DIR` before it stops. This covers a migration stop, an exit 3, and a repo-guard skip. For a drive-loop pass, `lock.sh release` already leaves the lock to the loop (checked at origin/main: `RELEASED (kept by the drive loop)`), so manage.md needs no separate rule for that case. Nothing else changed.

Changes:
- Scope 1: new `(respec 3)` bullet "Release on a required stop".
- Acceptance criteria: new `(respec 3)` criterion. After such a stop in a pass outside a drive loop, `lock.sh status` shows no lock for this project, and upgrade step 1 does not refuse on it. In a drive-loop pass the loop keeps the lock.
- Diagram: added the edge `C2 -required left-> L[lock.sh release] -> X[blocked]`.
- Appended `## Re-spec 3 - 2026-11-16`.

Diagrams: the existing flowchart for the start-of-pass control path, plus the new release edge.

Lint: `ticket-lint.py` exits 0 with no errors.

Open questions: none.

Overlap: none. This is unchanged from gate 3, which found that ENG-050, 054 and 056 do not touch these files.

Carried-over note: Type stays Chore with Milestone none, as given. Earlier reports flagged that the change reads as a Feature.
