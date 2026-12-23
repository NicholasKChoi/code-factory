# Tech-lead report: batch ENG-286-ENG-286

Decision: no blockers, no untested hotspots. PR #388 updated.

PR (update): https://github.com/NicholasKChoi/code-factory/pull/388, base `main`, head b50ed71a339a5376d04edb2ff547ce8216a84814 (already at origin; push.sh was a no-op fast-forward from 57bbad7 to b50ed71). Body rewritten.

## Merge risk
**medium** - changes the call form of a bare-form allow-rule script that every command opens with and that `scripts/run.sh` calls on every run; backward-compatible in output and a revert undoes it.

## Review focus
- `scripts/locate.py:16-26` - config read in a child interpreter so a non-object or invalid config keeps the old traceback and exit 1 - pinned by `tests/acceptance/models/locate.json` transitions `repo-config-invalid`, `repo-config-list` (assert exit 1 and traceback lines).
- `scripts/locate.py:29-46` - resolution order and legacy-dir rule - pinned by `tests/acceptance/test_locate.py` `test_env_var_wins_over_config_and_default`, `test_empty_env_var_is_ignored`, `test_legacy_dir_used_only_when_default_has_no_git`.

## Reviewed
`origin/main...eng-286-port-locate` (merge base 9ce9418; commits 5b1b6d4, 57bbad7, b50ed71), 19 files, +352/-52. Invariants checked: rules agree across agents (prompt call lines all switched, no remaining `locate.sh` outside frozen migrations, model origin, and negative assertions), plugin paths portable (`${CLAUDE_PLUGIN_ROOT}`), merging stays gated (locate only prints a path). Model `origin.commit` 5351180 is an ancestor of main. Rework 2 test-only changes (`test_drive_end.py` import restore, `test_stale_body_port.py` loads plugin by path) are test isolation only.

## Notes (non-blocking)
- None requiring action. The PR touches no state format, so no migration is needed.

## Verdict
verdict: OPENED
pr: ENG-286 388 b50ed71a339a5376d04edb2ff547ce8216a84814 update
body: 388 rewritten
