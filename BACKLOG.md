# Backlog

- Add shellcheck to `commands.lint`: lint is only `bash -n`, which misses unquoted expansions and
  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
- No prompt names who pushes rework commits to a branch whose PR is already open: commands/manage.md (babysit
  ESCALATE sends a task to rework; the batch gate skips tasks that already have a PR) and agents/tech-lead.md:64
  (pushes only when opening PRs). Source: M1 design pass 2026-11-14.
- `agents/babysitter.md:43` stages with `git add -A`, which CLAUDE.md forbids in the code repo (M1 ticket F may fix it
  in passing). Source: M1 plan 2026-11-14.
- `graph.sh list` with no columns exits 1 ("unknown column:"); a harness test had to pass `id`. Source: ENG-001 implementer.
- The lock renewer's orphaned `sleep 20` in scripts/drive-loop.sh keeps the loop's output pipe open after exit, so a caller capturing
  output through pipes waits up to 20s. Source: ENG-009 implementer.
- scripts/drive-loop.sh:69-72: killing the background lock renewer leaves its `sleep 20` child holding the loop's stdout and stderr open; duplicate of the item above. Source: ENG-009 review.
- scripts/discovery.sh: no acceptance test checks that only `standalone` can be due early (a `milestone` scanner with a new issue must not be). Source: ENG-002 review 3.
- design/M1.md `remove` table has no row for a path inside a checkout; ENG-003 rework makes it exit 2 `inside checkout <ancestor>`. Add the row (and the exit-2 case for an absolute or `.`/`..` `worktreeRoot`) so `scratch` and `clean` state it the same way. Source: ENG-003 review 1.
- scripts/checkout.sh: git calls not wrapped in `git_q` (e.g. `update-ref --stdin`) print git's own unprefixed error before the prefixed `failed:` line, and the trap after a `git_q` failure reads `failed: return 1`. Source: ENG-003 implementer 2.
