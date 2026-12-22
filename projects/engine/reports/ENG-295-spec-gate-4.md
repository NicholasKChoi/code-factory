# ENG-295 spec-gate 4

Read at origin/main. ENG-269 (code-repo.py, and its edit to the init-state.sh header) is not integrated (needs_spec, no branch), so the ticket's references to it are taken from its ticket. Lint errors are only "does not exist" for `scripts/code-repo.py`, `init-state.py`, and `migrate-state.py`, which the ticket marks as new or as other tickets' end state. Sibling-overlap warnings (ENG-270, ENG-271 and ENG-272 on `commands/init.md`, `commands/upgrade.md`, `README.md`, `test_allow_coverage.py`) touch different lines (the `EXEMPT` key, the call line), so they can run in parallel and rebase cleanly.

## Checks
- The gap from spec-gate 2 (legacy-worktree case "changes nothing" while the script writes the exclude entry first) is fixed in Scope item 1, criterion 4, and the Re-spec 1 section. It matches `scripts/init-state.sh`: the exclude write precedes the `.git` file check.
- Grounded: `init-state.sh`, `commands/init.md` lines 22, 26 and 30, `fixture.py:170`, `test_init_state.py:15`, the `test_allow_coverage.py:28` EXEMPT key, and the `migrate-state.sh` and `code-repo.sh` headers all exist as described. `modelcheck.py` already lists `init-state` in BASE_NAMES, so the model-missing check applies once the .sh is deleted.
- Behavior as written matches the .sh: exit 1 on unbound `$1`, 128 on failed `git rev-parse`, the clone order (origin first, then local branch, then new), the `.gitignore` bytes, the tracking config, the `code-factory.repo` config.
- `test_state_clone_migration.py` uses stubs named `init-state.<ext>` in a fake plugin and is unaffected. Migration 001 resolves the call at run time (`resolve init-state`) and is frozen.
- Invariants, Risk `standard` (no criticalPaths entry), no open questions, `On merge: none`, input validation (no new boundary structure), and unverified assumptions are all fine. The model design (states, inputs, totality) is left to the implementer by design.
- The `worktree:` line coordination with ENG-296 matches Scope's rule (pin the base's migrate-state file name).

## Notes
- Depends on ENG-269 (not yet integrated); the implementer starts only when its tip exists.
- The ticket relies on ENG-269 having edited the `init-state.sh` header; the docstring rule holds either way.

## Verdict
verdict: READY
