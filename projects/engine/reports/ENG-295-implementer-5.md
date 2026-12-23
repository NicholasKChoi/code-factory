# ENG-295 implementer report 5

- Ticket ENG-295, branch `eng-295-port-init-state`, tip `5f00606f6ea18c887139e1591e97d0ac44a5ed63` (one commit on base `5351180519d178bd78d64707de780835537982d9`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-295-port-init-state`.
- The checkout did not exist before the call, so no own-commit check applied.

## Files touched

- `scripts/init-state.py` (new): the port. The docstring is the old header with the script's own name changed.
- `scripts/init-state.sh`: deleted.
- `tests/acceptance/models/init-state.json` (new): 17 states, 6 inputs, 23 transitions, 47 `impossible` entries. `origin.commit` is the base tip `5351180...`.
- `tests/acceptance/test_init_state_model.py` (new): a `ModelCase` subclass, plus `ModelOriginTest`. `ModelOriginTest` checks that the `.sh` is gone and the `.py` exists, that the `.py` has the shebang and never names the `.sh`, and that the `worktree:` line names the `migrate-state` file that exists.
- `tests/acceptance/test_init_state.py`: the script path changed to `.py`. Added `test_failed_clone_ends_with_gits_exit_status_and_no_cloned_line`.
- `tests/acceptance/fixture.py`: `Scratch._make_state` runs `scripts/init-state.py`.
- `tests/acceptance/test_allow_coverage.py`: the `EXEMPT` key is now `init-state.py`.
- `commands/init.md`: the call line is now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/init-state.py" "$FACTORY_DIR"`, and the two prose mentions name `.py`.
- `docs/guide.md`: line 160 names `init-state.py`. The ticket said no doc names the script, but this one did, and criterion 10 requires it to change.
- `scripts/code-repo.py`: the docstring names `init-state.py`.

## Tests run

- The model passed on the live `.sh` before the `.py` existed: 23 tests OK.
- `python3 scripts/test-parallel.py` on the final tree: 129/129 modules passed.
- `commands.lint` pieces: `bash -n` over `scripts/*.sh` and `migrations/*.sh`, `py_compile`, `test_allow_coverage` (20 tests OK), `test_load_budget` (8 tests OK), and `migration-check.py`. All passed. `shellcheck` was not run (not installed locally; lint skips it).
- `commands.unit` (`bot/tests`): 163 tests OK, 66 skipped for missing `discord.py` (a known tooling gap).
- Invariants encoded:
  - The origin branch is tried before the local branch.
  - `.gitignore` bytes are exact.
  - The `code-factory.repo` config is the main checkout root, including from a linked worktree.
  - The exclude entry is written exactly once across reruns, in fresh, exists and legacy-worktree cases, and not at all for a state dir outside the repo.
  - The exclude entry is written before the `worktree:` line.
  - No argument exits 1, naming the script on stderr.
  - A run outside a git repo exits 128 with git's `fatal:` on stderr.
  - A failed clone exits with git's status and prints no `cloned:` line.
- There is no acceptance spec of the ticket's own: the model and the existing `test_init_state.py` are ordinary acceptance-style tests that `test-parallel` ran.

## Pre-existing tests edited

- `tests/acceptance/test_init_state.py` (`init` helper): script path `.sh` to `.py`. Assertions are unchanged (ticket Scope item 3).
- `tests/acceptance/fixture.py:Scratch._make_state`: path change only.
- `tests/acceptance/test_allow_coverage.py:EXEMPT`: key change only. The exemption text stays.

## Doc claims

- `scripts/init-state.py` docstring: the old header with `init-state.sh` changed to `init-state.py`. It matches `main` and `create`.
- `docs/guide.md` and `scripts/code-repo.py`: "init-state.py and checkout.sh tag/record the code repo". `init-state.py:main` sets the `code-factory.repo` config.
- `commands/init.md`: `init-state.py` adds the dir to `.git/info/exclude` (`exclude_state_dir`), and `init-state.py` printed `worktree:` (`main`).

## Pinned outputs

- `worktree: <dir> (run migrate-state.sh to convert it to a clone)` is the line `migrate-state.sh` has at the base.
- The model pattern accepts `migrate-state.(sh|py)`. `test_the_worktree_line_names_the_migrate_state_file_that_exists` pins the file that exists.
- No-argument stderr is `usage: init-state.py <state-dir> [state-branch]`. The model pattern accepts the `.sh`'s bash unbound-variable text as well.

## Mutation checks

The `mutation-items.sh` run was `at 5f00606f6ea18c887139e1591e97d0ac44a5ed63 6d971fbd4af3c2d4`.

All breaks ran in the `mutate-ENG-295` scratch, a checkout of the branch. No provisioning was needed (stdlib only). Model breaks ran only the `py` impl (`-k test_py_`). The `tree-record.py` output before and after was identical: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing. The scratch is removed.

| item | break (`scripts/init-state.py`) | failing line |
|------|------|------|
| `claim test_init_state_model.py` transition `origin`, origin is checked first | `if False:` on the ls-remote condition (origin check skipped) | `test_init_state_model.py`, `test_py_origin`: stdout pattern `from origin` (`modelcheck.py` stream check) |
| claim: branches tried in order | the local branch tried first (rejected alternative) | `test_py_origin`, same stdout pattern |
| claim: the `local` clone's remote is origin | drop `remote set-url` | `test_py_local`: `is_cloned_local` false |
| claim: `local-no-origin` removes the remote | drop `remote remove` | `test_py_local_no_origin`: `is_cloned_local_no_origin` false |
| claim: the local clone is from the git common dir | clone from `url` | `test_py_local`: exit 128 != 0 |
| claim: `.gitignore` bytes | drop the `scratch-*/` line | `test_py_new`: `is_created` false |
| claim: `projects/` exists | skip `makedirs` | `test_py_new`: `is_created` false |
| claim: new repo gets remote and tracking | drop `track` | `test_py_new`: `is_created` false |
| claim: the exclude entry is added once | always append | `test_py_again_clone_synced` and 6 others: state predicate false |
| claim: the root is the git common dir's parent | `--show-toplevel` (rejected alternative) | `test_py_linked_new` and `test_py_linked_sync`: state predicate false |
| claim: a relative path is relative to the cwd | relative to the repo root | `test_py_relative`: `is_created` false |
| claim: the second argument names the branch | ignore argv[1] | `test_py_branch`: stdout pattern `feature-state` |
| claim: a state dir outside the repo adds no entry | always add an entry | `test_py_new_outside`: `is_created_outside` false |
| claim: rerun on a clone rewrites the config | skip the rewrite | `test_py_sync_config` and `test_py_linked_sync`: `is_clone_synced` false |
| claim: a worktree dir does not fall through to the clone | skip the worktree branch | `test_py_legacy_lists` and `test_py_legacy_again`: stdout pattern `worktree:` |
| claim: the worktree case still gets the exclude entry before the line | write the entry after the worktree check | `test_py_legacy_lists`: `is_legacy_listed` false |
| claim: no argument exits 1 | return 0 | `test_py_no_arg`: exit `0 != 1` |
| claim: outside a repo exits 128 | swallow git's status | `test_py_no_repo`: exit `0 != 128` |
| claim: a clone prints the origin message | use the local-branch text | `test_py_origin`: stdout pattern |
| claim: config written last on create | skip the final config write | `test_py_new`, `test_py_local` and others: state predicate false |
| tests/acceptance/test_init_state.py:62 | `sys.exit(1)` instead of git's status (`init-state.py:git`) | tests/acceptance/test_init_state.py:70 |
| claim tests/acceptance/test_init_state.py:62 ends with git's exit status | `sys.exit(1)` instead of git's status | tests/acceptance/test_init_state.py:70 |
| claim tests/acceptance/test_init_state.py:62 no cloned line | print `cloned: early` before the clone | tests/acceptance/test_init_state.py:71 |
| tests/acceptance/test_init_state.py:70 | `sys.exit(1)` | tests/acceptance/test_init_state.py:70 |
| tests/acceptance/test_init_state.py:71 | print `cloned: early` before the clone | tests/acceptance/test_init_state.py:71 |
| tests/acceptance/test_init_state.py:72 | `makedirs(state_dir)` before the clone | tests/acceptance/test_init_state.py:72 |
| tests/acceptance/test_init_state_model.py:335 | create `scripts/init-state.sh` | tests/acceptance/test_init_state_model.py:336 |
| claim tests/acceptance/test_init_state_model.py:335 the sh is gone | create `scripts/init-state.sh` | tests/acceptance/test_init_state_model.py:336 |
| claim tests/acceptance/test_init_state_model.py:335 the py exists | move the `.py` away | tests/acceptance/test_init_state_model.py:337 |
| tests/acceptance/test_init_state_model.py:336 | create `scripts/init-state.sh` | tests/acceptance/test_init_state_model.py:336 |
| tests/acceptance/test_init_state_model.py:337 | move the `.py` away | tests/acceptance/test_init_state_model.py:337 |
| tests/acceptance/test_init_state_model.py:339 | shebang `#!/usr/bin/python3` | tests/acceptance/test_init_state_model.py:342 |
| claim tests/acceptance/test_init_state_model.py:339 python shebang | shebang `#!/usr/bin/python3` | tests/acceptance/test_init_state_model.py:342 |
| claim tests/acceptance/test_init_state_model.py:339 never names the sh | docstring usage `init-state.sh` | tests/acceptance/test_init_state_model.py:344 |
| tests/acceptance/test_init_state_model.py:342 | shebang `#!/usr/bin/python3` | tests/acceptance/test_init_state_model.py:342 |
| tests/acceptance/test_init_state_model.py:343 | drop `.py` from every name | tests/acceptance/test_init_state_model.py:343 |
| tests/acceptance/test_init_state_model.py:344 | docstring usage `init-state.sh` | tests/acceptance/test_init_state_model.py:344 |
| tests/acceptance/test_init_state_model.py:346 | worktree line names `migrate-state.py` | tests/acceptance/test_init_state_model.py:354 |
| claim tests/acceptance/test_init_state_model.py:346 names the file that exists | worktree line names `migrate-state.py` | tests/acceptance/test_init_state_model.py:354 |
| tests/acceptance/test_init_state_model.py:353 | add `scripts/migrate-state.py` | tests/acceptance/test_init_state_model.py:353 |
| tests/acceptance/test_init_state_model.py:354 | worktree line names `migrate-state.py` | tests/acceptance/test_init_state_model.py:354 |

## Codegen, build, lint

- Codegen and build are unset in `REPO.md`.
- Lint passed except `shellcheck`, which was not available (`commands.lint` skips it).
- I found no `init-state.sh` message reader in `scripts/`, `bot/`, `hooks/` or `tests/`. `commands/init.md` reads only the `worktree:` prefix. The remaining mentions are `scripts/migrate-state.sh`'s header (out of scope per ticket), `modelcheck.py`'s bare name list, and the model's `origin.path`, which names the old `.sh` correctly.

## Invariant check

- Plugin paths stay portable: the call line keeps `${CLAUDE_PLUGIN_ROOT}`.
- The state layout, `.gitignore` bytes and config keys are unchanged, so no migration or `stateVersion` bump is due.
- The script runs only `git`, never `gh`.
- No `bot/` change.
- Migration 001 is untouched and reaches the script through its existing resolver. `test_state_clone_migration` passes.

## Unverified assumptions added

- None added to the ticket. The model's cwd option is faked by wrapping `self.s.run` in the test class (`_fresh_scratch`), because `ModelCase` offers no cwd option. This is a deviation, not an unverified assumption: `modelcheck.py` is unchanged.

## Defects fixed / out-of-scope findings

- None found in code this ticket adds. Out of scope, noted: `scripts/migrate-state.sh` still says "older init-state.sh" in its header, which is the `migrate-state` port's to change.

## Verdict
verdict: needs_review
tip: 5f00606f6ea18c887139e1591e97d0ac44a5ed63
