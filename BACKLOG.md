# Backlog

- (milestone) Build an acceptance harness: scripts are tested by hand in a scratch repo under `$TMPDIR` (CLAUDE.md),
  so the acceptance gate reports SKIPPED on every ticket. A `tests/` runner that builds a scratch code
  repo and state clone and runs each script's commands would let it check them. Evidence: no tests
  outside `bot/tests/`; scripts/ has 17 untested shell scripts.
- Add shellcheck to `commands.lint`: lint is only `bash -n`, which misses unquoted expansions and
  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
- (standalone bug) Priority: high. ticket-lint.py rejects `Type: Docs`: `scripts/ticket-lint.py` TYPES
  lacks Docs, though templates/ticket.md and pipelines/docs.md define it. GitHub issue #27.
  Source: discovery standalone 2026-11-14, high. Report: discovery/standalone-2026-11-14-1.md
- (milestone) Task checkouts as clones instead of worktrees: task worktrees can't be created in a sandboxed
  session (GitHub issue #28). Recommendation: standalone chore, Priority high, or milestone (touches
  several agents). Source: discovery standalone 2026-11-14, standard. Report:
  discovery/standalone-2026-11-14-1.md
- (docs) Document `/code-factory:managers` and the prompt-footer hook (`hooks/register.ts`): neither
  README.md nor docs/guide.md mentions them; only CHANGELOG.md does. Source: discovery docs
  2026-11-14, standard. Report: discovery/docs-2026-11-14-1.md
