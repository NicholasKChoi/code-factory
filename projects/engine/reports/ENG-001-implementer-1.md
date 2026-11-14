# ENG-001 implementer report 1

- Ticket ENG-001, branch eng-001-acceptance-harness-fixture, tip 025c7562a47e8c59e327eb1782739dc0d55643be (2 commits on main d0b15a2)
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-001-acceptance-harness-fixture
- Status: needs_review

## Files
- tests/acceptance/fixture.py: PLUGIN_ROOT, Scratch, ScratchCase (isolated env, stub gh, legacy_worktree, add_row, cleanup incl. on construction failure)
- tests/acceptance/test_fixture.py: env isolation, layout (both modes), run/timeout/check, add_row, legacy_worktree, no-state raises (extra file, covers the harness criteria)
- tests/acceptance/test_init_state.py: 5 cases from the criteria
- tests/acceptance/test_locate.py: env, relative stateDir, default, legacy (2 rows), inside state dir (with_state=True)
- .gitignore: `__pycache__/`
- CHANGELOG.md: Unreleased entry
- CLAUDE.md: script-check bullet names commands.acceptance

## Tests
- `python3 -m unittest discover -s tests/acceptance` from the worktree: Ran 28, OK (exit 0), runs all four files. Recorded once as the harness run; reran after small edits.
- `python3 -m unittest discover -s bot/tests`: 67 run, OK (skipped=18, discord.py).
- Invariants encoded: init-state/locate behavior pinned, no script/template/migration change; gh stubbed, no `gh pr` call.
- Pre-existing tests edited: none.

## Doc claims
- CHANGELOG: describes fixture.py, stub gh, private git config, no inherited CODE_FACTORY_*; true per fixture.py Scratch.__init__ and tests.
- CLAUDE.md: "A script with cases in `tests/acceptance/` is also checked by `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`)." True once On merge sets commands.acceptance.

## Pinned outputs
None beyond init-state/locate header prefixes (`created:`, `exists:`, `cloned:`, `worktree:`, `from origin`, `from the local branch`).

## Mutation checks (all undone; scripts restored via git checkout, git status clean)
- locate.sh legacy condition `! -e` -> `-e`: both legacy tests failed.
- locate.sh CODE_FACTORY_DIR branch -> `if false`: test_env_var_wins failed.
- locate.sh relative stateDir join removed: test_relative_state_dir failed.
- init-state.sh .gitignore content changed: test_new_state_dir failed.
- init-state.sh exclude grep guard removed: exclude-once test failed.
- init-state.sh origin set-url removed: local-branch test failed.
- init-state.sh worktree branch -> `if false`: worktree test failed.
- fixture.py: env var pop removed -> test_parent_factory_vars_do_not_leak; per-call env replaces -> test_per_call_env_is_merged; timeout removed -> test_run_applies_a_timeout; add_row/legacy_worktree guards removed -> no-state raises test; GIT_CONFIG_GLOBAL /dev/null -> env/gitconfig tests; default gh exit 0 -> test_gh_is_a_stub; detached -> named branch -> test_legacy_worktree_detached; state always built -> without_state/layout tests.
- The legacy_worktree guard removal surfaces as an error in the same test (mocked subprocess returns None), still on the no-state test.

## Codegen / build / lint
- codegen, build: unset. Lint: `bash -n` on scripts/*.sh and migrations/*.sh clean; py_compile of bot, scripts, tests/acceptance clean.

## Invariants
- State upgrades: no change to init-state.sh, templates, migrations. Merging gated: no gh pr use; gh is a stub.

## Unverified assumptions
None added.

## Notes and out-of-scope
- `graph.sh list` with no columns exits 1 ("unknown column:"); the test passes `id`. Possible usability bug in graph.sh, left alone.
- Mutation runs before the construction-failure cleanup fix left 56 `cf-acceptance-*` dirs in /tmp (not deleted: glob rm not allowed). A clean run leaves none (checked).
- test_fixture.py is not in the ticket's file list; added to carry the harness criteria.
