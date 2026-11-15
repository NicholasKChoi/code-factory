# Tech-lead: batch ENG-002 (tech-lead-1)

**Decision: PR opened (no blockers, no untested hotspots)**

## Opened PRs (bottom to top)

- ENG-002: https://github.com/NicholasKChoi/code-factory/pull/34 (draft), base `main`, head `eng-002-acceptance-cases-lock-graph-discovery` at `e408d1a5cf64615fe44ea9e2872e8ebf5bbc1bb6`

### Merge risk
**low** - test files and a changelog entry only; no script, public surface, or `criticalPaths` symbol changes, and a revert fully undoes it.

### Review focus
No hotspots: the change adds tests only and alters no runtime behavior; the full acceptance suite passes at the tip (60 tests, 1 expected failure).

## What I reviewed

- Range: `118c181..e408d1a` (merge-base = origin/main tip), 3 commits.
- Files: `tests/acceptance/test_lock.py` (+165), `tests/acceptance/test_graph.py` (+128), `tests/acceptance/test_discovery.py` (+123), `CHANGELOG.md` (+5). Total +421/-0.
- Invariants: none of the six apply (paths are `tests/**` and `CHANGELOG.md`); no `gh pr` calls, no script/template changes. `criticalPaths` (`scripts/lock.sh`, `scripts/migrate-state.sh`, `bot/sync.py`) untouched.
- Open questions: PROJECT.md has none.
- Isolation: `Scratch.run(env=...)` on main overlays `self.env` (fixture.py:57-60), so owner overrides keep `XDG_STATE_HOME` isolation; `NOBODY` blanks both owner vars.
- Ran `python3 -m unittest discover -s tests/acceptance` at the tip in a scratch detached worktree (removed afterward): `Ran 60 tests`, `OK (expected failures=1)`.

## Non-blocking notes

- `git push -u origin` over SSH hung for 8+ minutes in `ssh git@github.com git-receive-pack` (no output). I killed only those recorded PIDs (32746, 32748) and pushed over HTTPS with `gh auth git-credential` as a one-off `-c` helper. Branch is on origin at the same tip; the local branch has no upstream set (the `-u` did not complete). No new commits.
- `gh pr edit --body-file` fails on this repo with a GraphQL "Projects (classic) is being deprecated" error (`repository.pullRequest.projectCards`). I set the body via `gh api -X PATCH repos/.../pulls/34 -F body=@file`. Agents that use `gh pr edit` (tech-lead, rebase) will hit this; worth a BACKLOG/engine item.
- Out-of-scope finding already recorded by the ticket: `scripts/graph.sh` `list` with no columns exits 1 ("unknown column: ") although its usage header says `[col ...]` is optional; pinned as `expectedFailure` in `tests/acceptance/test_graph.py` (`test_list_without_columns_prints_ids`). BACKLOG candidate.
- On merge: ticket asks for a REPO.md `exemplars` entry for `tests/acceptance/test_lock.py`.
