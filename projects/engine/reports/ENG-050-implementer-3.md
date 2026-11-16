# ENG-050 implementer-3 (Rework 2)

- Branch eng-050-stale-worktree-admin-dirs-fetch-gc, tip aef02b3336c1316271ddcfc3a179d63101552e62, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-050-stale-worktree-admin-dirs-fetch-gc. Not pushed.
- Files: `tests/acceptance/test_discovery.py` only (plus the ticket's two Rework 2 boxes ticked).
- Cause: newer git runs `git maintenance run --auto`, whose gc task runs `gc --quiet` without `--auto`, so the `pre-auto-gc` hook never fires. The old control failed for that reason, not loose-object counts.
- Fix: the test `test_due_fetches_without_starting_auto_maintenance` now sets `GIT_TRACE2_EVENT` and looks for a `child_start` event whose argv contains `maintenance`. It first checks the trace file exists. `due` must leave no such child and must move `origin/main`. The control is a plain `git fetch` that must start one. Both git versions start the maintenance child on every fetch, so no object-count setup is needed.
- Mutation: removed `--no-auto-maintenance` at `scripts/discovery.sh:18`. The test failed on `[['git','maintenance','run','--auto','--quiet']] != []`. Restored with `git checkout`.
- Full acceptance suite (`python3 -m unittest discover -s tests/acceptance`): 311 tests, OK. Git 2.43.0. I could not run it on the newer CI git.
- Doc claims added: none. Pre-existing tests edited: only the one this rework named (the renamed discovery test).
- Unverified assumption not added to the ticket: newer git still starts a `maintenance` child on plain fetch. This is true at 2.43 and matches how CI's git behaves per the failing hook. The trace2 `child_start` argv shape was observed at 2.43 only.
- Status: needs_review.
