# ENG-005 ticket author report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-005-migration-005-task-clones.md` (lint clean).

Summary: "Add migration 005 and checkout.sh convert (task worktrees become clones)". Feature, M1, component scripts (also touches migrations and templates), Risk high (rewrites every user's in-flight checkouts; order of steps decides whether work survives; same class as `migrate-state.sh`; guarded by "State upgrades are never skipped"). About 170 lines of bash. Depends on ENG-003 (must be `integrated`; it reuses ENG-003's helpers and the `allow.sh` rule; ENG-003 depends on ENG-001, so the fixture and `commands.acceptance` exist). Covers M1.5 and the migration part of M1.2.

Files: `scripts/checkout.sh` (`convert`), new `migrations/005-task-clones.sh`, `templates/REPO.md` (`stateVersion: 5`, `worktreeRoot` comment), `CHANGELOG.md`.

Criteria cover:
- Work preservation (committed, local-only, modified, untracked).
- The clone contents contract and git config of a converted clone.
- Origin refs with origin reachable and unreachable.
- Nested `debug/<id>`, detached, other-repo, and broken-link worktrees.
- Leftover `.cf-convert.*`.
- The `CODE_FACTORY_MOUNTINFO` mount check (runs before any change).
- Failure safety at each step.
- Admin-dir removal failure printing `cleanup:`.
- Idempotence and quiet.
- Usability afterwards (`task` no longer exits 5).
- `required: yes` and the `state-version.sh` listing.
- Exit-code pass-through.
- Opt-in detection cases (Q3 pattern: `graph.sh` or `lock.sh` rule at any path; `run.sh` rule gives `--with-run`).
- `allow.sh` runs before `convert`, and its failure prints `cleanup:`.
- No `gh` call.
- Usage.
- CHANGELOG, lint, and the test gates.

The design's Q4 answers (HEAD on `refs/heads/<branch>`, no other local branches, drop code-repo-mirrored origin refs before the origin fallback) are in Scope as the design's steps and pinned by a criterion.

Diagrams: a Mermaid data-flow flowchart (crosses components) and a read/act/record flowchart of `convert` for one worktree.

Choices to note:
- ENG-003 does not fix helper names, so the ticket refers to them by role and tells the implementer to read ENG-003's merged `checkout.sh`.
- Unverified assumptions list the git behaviors that a test can only partly exercise: `--single-branch` clone refs, `git reset -q` after the `.git` swap, the worktree gitdir layout, and the mountinfo format. The real sandbox read-only mount is faked with `CODE_FACTORY_MOUNTINFO`.
- No scratch/clean ticket id was known, so the ticket says "the scratch and clean ticket" for the shared dispatch and header (whichever merges second rebases).
- `scripts/migrate-state.sh`'s header is left alone: it describes migration 001 and stays true.
- On merge is `none`.

Open questions: none.

Overlaps: none that throw work away. `scripts/checkout.sh` dispatch and usage header are shared with the scratch and clean ticket; the prompt ticket owns every doc that states the worktree model.
