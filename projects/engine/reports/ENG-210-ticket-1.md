# ENG-210 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-210-state-scratch-files-ignored.md

Summary: Bug, component templates, standalone, Risk standard, about 60 lines, no dependencies. The cause is that `scripts/init-state.sh` writes a `.gitignore` of only `worktrees/` and no migration ever added scratch rules. Agents that fall back to "a dir in your checkout" (`references/common.md` Shell commands) from the state dir then get scratch files committed. This repo's own state branch tracks `projects/engine/scratch-implementer-ENG-203/mut.py`.

Scope:
- Ignore directory-only rules for `scratch/` and `scratch-*/` at any depth, so ticket files with "scratch" in the name stay tracked.
- New migration 017 that appends the rules, keeps existing lines, is idempotent, and untracks matching files with `git rm --cached` without committing.
- `stateVersion` 17.
- A `references/common.md` bullet fix: the fallback is never under the state dir; use `$TMPDIR` or `/tmp`, as `agents/suite.md` does.
- Update the `.gitignore` assertion in `test_init_state.py`.
- A new migration acceptance test.

Diagrams: none (single-component).
Open questions: none.
Overlap with other tickets: none. No siblings.
Lint: `ticket-lint.py --graph --spec` is clean after I added the two invariants it flagged.
Risk: no `criticalPaths` file is touched.
Self-check items 1-15 and 17: not run; the ticket is standard risk, so spec-gate runs them.

## Proposed docs item

Title: `Document the state dir's .gitignore and what the state branch tracks`
Code: `scripts/init-state.sh` (the `.gitignore` it writes), `migrations/017-state-scratch-ignore.sh`.
Claim: the state dir ignores `worktrees/` and scratch directories (`scratch/`, `scratch-*/`). Agent scratch files must not be written under the state dir.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-210-state-scratch-files-ignored.md
risk: standard
questions: 0
