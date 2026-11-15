# batch-ENG-010-ENG-010 tech-lead report 1

Decision: PASS. Opened 1 draft PR, with no blockers and no untested hotspots.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/52 (base `main`, head `eng-010-shellcheck-in-lint` @ e5e6c023ff534eac909d377cfea1836a15462130, draft)

### Merge risk
**low** - a revert fully undoes it, it touches no public surface or `criticalPaths` file, and the drive-loop change is a value-preserving declare/export split covered by the drive-loop acceptance run.

### Review focus
No hotspots: the CI change is one added command, and the only script edit splits a declare/export without changing the value, the export, or the exit status under `set -e`.

## What I reviewed
- Range: `origin/main..eng-010-shellcheck-in-lint`, 2 commits (92d5630, e5e6c02).
- Files: `.github/workflows/ci.yml` (+2/-1), `scripts/drive-loop.sh` (+2/-1), `CLAUDE.md` (+3/-3), `CHANGELOG.md` (+1). Total +8/-5.
- I ran `shellcheck -S warning scripts/*.sh migrations/*.sh` (0.9.0) in the scratch: no output, exit 0.
- Invariants:
  - Merging stays gated: no gh pr create, ready, or merge step was added.
  - State upgrades are never skipped: no REPO.md, state format, or layout change, so no migration is needed.
  - `lock.sh` and `migrate-state.sh` are untouched, so no `criticalPaths` change.
  - No open questions exist.

## Non-blocking notes
- The implementer report's claim is wrong, though the code is fine. It says the SC2155 split makes a failing `hostname` abort under `set -e`. Bash gives the assignment the exit status of the last command substitution, which is `$(date +%s)`. A failing `hostname` stays masked exactly as before.
- `gh pr edit --body-file` failed with the GraphQL Projects (classic) deprecation error. I set the body through the REST API instead (`gh api -X PATCH repos/.../pulls/52 -F body=@file`).
- Ticket Risk says `high` while the manager passed `standard`. The `high` came from the possibility of touching `criticalPaths` scripts, which this diff does not do.
- The PR's Preview checks carry the ticket's unverified assumptions. They are checked by this PR's CI run (shellcheck on `ubuntu-latest`, and the runner's version reporting no new findings) plus the unexercised `shellcheck-py` venv route.
- On merge (manager): apply the `commands.lint` string from reports/ENG-010-implementer-1.md, plus the REPO.md CI behavior and Tooling gaps edits the ticket lists.
- The repo CLAUDE.md says "No feature branches or PRs", which conflicts with the factory's PR flow. I followed the manager's batch instructions.
