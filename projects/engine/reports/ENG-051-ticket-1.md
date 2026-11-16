# ENG-051 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-051-auto-upgrade-state-in-manager-pass.md (lint clean)

Summary: Chore, component commands, Risk high (order of operations and lock, state rewrite, a new REPO.md field with migration 007), about 120 lines of prose and a small migration, no dependencies. Covers: auto-apply under the lock, stateVersion per migration, stop-and-fallback on `unattended: no`, exit 3, or nonzero, `upgrade.auto` gate, cleanup lines to handoff, per-migration log line, manual upgrade as no-op, doc updates (README, docs/guide.md, init.md, manage.md, upgrade.md), CHANGELOG.

Diagram: flowchart of the pass start (read, lock, run migration, record).

Open questions (owner):
- Value migration 007 writes for `upgrade.auto` in existing repos (true as in the issue, or false to opt in).
- Meaning of a missing `unattended:` header on migrations 001 to 006.

Notes:
- Type: the manager gave Chore, but the change alters owner-visible drive behavior; consider Feature.
- The version check sits before the lock in manage.md, so the ticket moves the auto-upgrade to after lock acquisition.
- No overlap with open tickets found by file name; the migration scope does not touch scripts/migrate-state.sh. No scratch checkout used. No search or mutation criteria, so no commands to run.
