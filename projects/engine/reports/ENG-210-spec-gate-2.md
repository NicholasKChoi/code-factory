# ENG-210 spec-gate

ticket-lint: exit 0, no errors or warnings. Read at origin/main (fetched).

Checked against the code:
- `scripts/init-state.sh` line 47 writes `printf 'worktrees/\n'` as the only `.gitignore` content. `tests/acceptance/test_init_state.py` `test_new_state_dir` pins exactly that. It is the only test that asserts `.gitignore` content (grep of tests, scripts, commands, docs).
- `templates/REPO.md` `stateVersion` is 16 and the highest migration is `016-board-retro.sh`, so 017 is the next number. No test hardcodes 16 or 17. `scripts/migration-check.sh` enforces the match. `test_hub_files_migration.py` exists as the named style model.
- `references/common.md` line 69 is the only statement of "a dir in your checkout". `agents/suite.md` line 29 gives the `$TMPDIR` or `/tmp` fallback the bullet is told to match. `agents/research.md` and `pipelines/retro.md` already use the scratchpad directory.
- `docs/guide.md` line 192 says only that `worktreeRoot` is gitignored. That stays true, so no stale doc.
- Header rules in `commands/upgrade.md` "Writing a migration" are cited correctly.
- The unverified `git rm -r --cached` assumption is listed. The prose criterion is on `references/common.md`, which is text no test can run, so a reviewer may confirm it.
- No exception clause is added. The risk is standard, which fits because no `criticalPaths` symbol changes.

Notes (non-blocking):
- The migration's printed count is in Scope but no criterion checks it. A test could assert that it names the number untracked.
- The two regression criteria (the last two) overlap. They are harmless.

## Verdict
verdict: READY
