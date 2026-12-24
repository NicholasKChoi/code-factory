# Tech-lead report: ENG-310

Decision: no blockers, no untested hotspots. Opened one draft PR.

## PR
- https://github.com/NicholasKChoi/code-factory/pull/406, base `main`, new, head `192e98b1048ac60f070404e54f0d086921e0db13`

### Merge risk
**medium** - adds a public CLI flag to `allow.py` and rewrites users' settings files in a migration; backward-compatible (adding runs unchanged) and the only rules removed name deleted scripts, so they allow nothing.

### Review focus
- `migrations/021-prune-sh-rules.py:96-120` - a write that fails after the writability check could leave a half-pruned pair or a traceback instead of exit 3 - check that the failing file and each later file get a quoted `normal-shell:` line - pinned by `test_prune_sh_rules_migration.py`: test_a_failed_write_exits_3_with_one_quoted_line_for_it_and_each_later_file
- `scripts/allow.py:198-228` - a rule match that is too wide would drop a live rule or one under another plugin path - check the regex stops at the `.sh` name and the existence test uses the logical scripts dir - pinned by `test_allow.py`: test_removes_only_rules_whose_sh_is_gone_and_keeps_the_rest_in_order

## Reviewed
`git diff d7f67fa...192e98b1`: 5 files, +643/-20 (`migrations/021-prune-sh-rules.py`, `scripts/allow.py`, `templates/REPO.md`, two acceptance test files). Reviewable change +213/-19 LoC.
Checked invariants (state upgrades: migration plus `stateVersion` 21 present; merging gated: no `gh` calls), irreversibility (only stale rules removed), security (no secrets, no widened permissions), and contract (adding runs unchanged).

## Notes (non-blocking)
- Dependencies ENG-309 and ENG-297 are not at the base. While a `.sh` file still exists, its rule is kept, so the prune is safe.
- No `Fixes`/`Refs` line: the ticket names no GitHub issue.

## Verdict
verdict: OPENED
pr: ENG-310 406 192e98b1048ac60f070404e54f0d086921e0db13 new
