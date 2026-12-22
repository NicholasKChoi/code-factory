# Tech-lead gate: batch ENG-268-ENG-268

## Decision

No blockers and no untested hotspots, so the draft PR is open.

- https://github.com/NicholasKChoi/code-factory/pull/357, base `main`, new, head `73e0a6907ee5c6d3c51246a4614a52dff41321ec`

### Merge risk
**high** - a revert does not undo it: it rewrites the owner's `~/.claude/settings.json` and repo settings permission rules on upgrade (an external, permission-relevant side effect)

### Review focus
- [`migrations/020-python-allow-rules.py:141-165`](https://github.com/NicholasKChoi/code-factory/pull/357/files#diff-c299dc926c455492aa801dc1b3dd5e770801ba776ab4bbdf7ca3f35780bd37a3R141-R165) - wrong plan or write ordering could cause two failures. One: the repo file gets written before an unparsable user file stops the run, leaving the two half-upgraded. Two: a file that already holds every rule is still treated as pending, so a sandboxed auto-upgrade exits 3 on every pass and never converges. Check that `pending` holds only unreadable files or files missing a `--print` rule, that the unreadable ones sort first, and that the exit-3 lines cover `pending[i:]` - pinned by [`test_python_allow_rules_migration.py`: test_an_unreadable_selected_file_stops_the_run_before_any_write, test_a_write_that_fails_past_the_check_exits_3_and_the_rerun_converges](https://github.com/NicholasKChoi/code-factory/pull/357/files#diff-f4fcffae237f9bb717db419b82ca865f6fe3f001d95f199a2c534e20543ff186R263-R325)
- [`migrations/020-python-allow-rules.py:116-124`](https://github.com/NicholasKChoi/code-factory/pull/357/files#diff-c299dc926c455492aa801dc1b3dd5e770801ba776ab4bbdf7ca3f35780bd37a3R116-R124) - if the writability check misses a case, `allow` runs on a path it cannot write. The upgrade then stops with an error instead of printing the `normal-shell:` command the owner needs. Check the walk up to the nearest existing ancestor and the non-directory test - pinned by [`test_python_allow_rules_migration.py`: test_a_regular_file_in_the_path_exits_3_and_writes_nothing](https://github.com/NicholasKChoi/code-factory/pull/357/files#diff-f4fcffae237f9bb717db419b82ca865f6fe3f001d95f199a2c534e20543ff186R224-R231)
- [`migrations/020-python-allow-rules.py:45-49`](https://github.com/NicholasKChoi/code-factory/pull/357/files#diff-c299dc926c455492aa801dc1b3dd5e770801ba776ab4bbdf7ca3f35780bd37a3R45-R49) - if this group table drifts from `allow.py`'s groups, a repo that granted PR or merge scripts never gets their `python3` rules, and the first ported call in that group is denied. Check it against `WITH_RUN`, `WITH_PRS` and `WITH_MERGE` - pinned by [`test_python_allow_rules_migration.py`: test_every_rule_allow_adds_for_a_flag_infers_that_flag](https://github.com/NicholasKChoi/code-factory/pull/357/files#diff-f4fcffae237f9bb717db419b82ca865f6fe3f001d95f199a2c534e20543ff186R210-R220)

## Reviewed

- Range: `f85a7d6..73e0a69` (3 commits: 459c7e0, c4819d4, 73e0a69), bottom base `merge-base origin/main eng-268-migration-020` = f85a7d6.
- Files: `migrations/020-python-allow-rules.py` (+177), `commands/upgrade.md` (+12/-9), `commands/manage.md` (+2/-2), `templates/REPO.md` (+1/-1), `tests/acceptance/test_python_allow_rules_migration.py` (+379).
- Reviewable LoC: +192/-12, not counting tests.
- What I checked:
  - Invariants hold. State upgrades: the migration and the `stateVersion` 20 bump ship together, and 020 is the next free number on origin/main. Rules agree: no prompt still says migrations are only `.sh`. Merging gated: no `gh` calls. Paths portable: plugin paths use `${CLAUDE_PLUGIN_ROOT}`.
  - No script runs migrations itself (only `upgrade.md` step 2, reached through manage.md Auto-upgrade), so the new `.py` branch in step 2 covers every runner.
  - The migration's rule parsing matches `allow.py`'s rule form: unquoted path, space before the argument tail.
  - The project has no open questions.

## Non-blocking notes

- The two permission-bit tests (`test_a_read_only_user_file...`, `test_a_rerun_after_the_owner...`) skip under root, as the ticket says. The root-safe cases still pin the check.
- A user file holding rules only under an older plugin path does not select that file. The migration then creates the repo `settings.local.json` with the base rules, as the ticket intends.
- `commands.lint` does not `py_compile` `migrations/*.py`. This is out of scope by ticket: the CI ticket owns it.
- The PR body has no issue line: the ticket `Source` names no `GitHub issue #<n>`. The stack footer lists only #357: ENG-267 is integrated, and nothing stacked above has a PR.

## Verdict
verdict: OPENED
pr: ENG-268 357 73e0a6907ee5c6d3c51246a4614a52dff41321ec new
