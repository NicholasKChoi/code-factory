# Discovery: standalone, 2026-11-14 (first run)

Checked: BACKLOG.md (2 items), projects/ (empty, no tickets or QUESTIONS), open issues (#27, #28), CI (none: no GitHub Actions), Dependabot (403, disabled), TODO/FIXME/HACK in scripts, bot, commands, agents (none naming work), `bash -n scripts/*.sh` (clean). Lint drift skipped (first run, lint is only bash -n).

## Items

1. ticket-lint.py rejects Type: Docs (issue #27). standalone bug, Priority high, confidence high.
   Evidence: scripts/ticket-lint.py line 22 `TYPES = {"Feature", "Bug", "Chore"}`; lines 108-110 emit "must be exactly Feature, Bug, or Chore"; templates/ticket.md line 3 and pipelines/docs.md define `Type: Docs`. The linter contradicts the template and docs pipeline, so every docs ticket fails lint.
   Why: the docs pipeline cannot pass its own ticket lint.

2. Task checkouts as clones instead of worktrees (issue #28). standalone chore or milestone (touches implementer, stacking, simplify, rebase, tech-lead, review, suite, babysitter, cleanup, plus a migration), Priority high, confidence standard.
   Evidence: issue #28 has the error text (`git worktree add` read-only under `.git/worktrees` in a sandbox) and a proposal; CLAUDE.md and migration 001 already use the clone approach for the state dir. Pipeline is a judgment: the cross-agent scope suggests a milestone; the smaller alternative (drive-loop.sh creates worktrees outside the sandbox) is a chore.
   Why: with the sandbox on, every new ticket needs a manual owner handoff.

## Already in BACKLOG.md (skipped)
Acceptance harness; shellcheck in commands.lint.

## Watermarks
ci=none issue=28 alerts=none
