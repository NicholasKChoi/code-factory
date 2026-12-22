# ENG-310 spec-gate report 4

Read at `origin/main` (ENG-267 and ENG-268 integrated). No scratch checkout was made. ENG-309 and ENG-297 are not integrated, and the code this ticket changes does not need them.

The three gaps from report 2 are closed:
- Wrong-type handling is now stated. A non-object top level, `permissions` or a non-array `permissions.allow` exits 1 with a stderr line in the sandbox-check form, and the file stays byte-identical. The migration selects such a file, as 020's `read_rules` does.
- The docstring sentence to amend is the one the base holds ("Existing settings are kept; rules already present are not duplicated"). The `--print` paragraph and the "Prints ... added N rule(s)" sentence are named too.
- `migration-check.py` is marked new in ENG-297, and the archived implementation behind `allow.json` is described without naming a live `allow.sh`.

Lint: exit 0, one warning (`review-only` on the docstring criterion). It is accepted under item 2, because the criterion is on doc text no test can run. `test_load_budget.py` and `test_allow_coverage.py` are named in the same criterion.

## Notes

- Item 1, grounded: every symbol the ticket names exists at the base. These are `SCRIPTS` from `os.path.abspath(__file__)`, `parse` with `allow.py: unknown flag`, `read_settings`' sandbox wrong-type message, the `.tmp` plus `os.replace` write in `merge`, and 020's `read_rules`, `ours`, `not_writable`, `normal_shell`, `plugin.printed` and `plugin.script_cmd`. `main` runs `git rev-parse` before `locate`, so the "not a git repo exits non-zero, no write" case holds.
- Item 2: no existing test is hit. `test_pass_driver_migration.py:126` compares `stateVersion` with `max(numbers)`, which stays green when the migration and the bump land together. `test_python_allow_rules_migration.py:364` and the other migration tests derive their previous version from `number - 1`. Nothing pins the flag set (`test_allow_coverage.py` uses its own `ALL_FLAGS` for the three group flags). No test asserts the "not duplicated" sentence.
- Item 8: the design's Behavior rules ("migrations 020, 021" settings-file selection, the `allow --prune` rows) agree with the body.
- Item 10: `allow.py` is not in `criticalPaths` (only `lock.sh`, `migrate-state.sh`, `bot/sync.py` and three `checkout.sh` symbols). The ticket adds a flag that only removes rules, so `standard` holds.
- Item 11: the docs that list `allow` flags are `commands/init.md:204`, `commands/manage.md:64-66` and `commands/upgrade.md:37-47`. They describe the owner's setup command, which does not take `--prune`, so they stay true.
- Item 14: ENG-309 deletes the `.sh` files and ENG-310 prunes rules for them. The ticket depends on ENG-309 and removes no code that ENG-309 removes, so there is no overlap.
- Item 17: the ticket adds no rule exception.
- Item 15: the unverified assumptions cover read-only mounts, the two settings files and the header substring test.
- Item 13: the `.sh` rule match (`bash <scripts>/<x>.sh` followed by a space or `)`) agrees with the rule shapes `allow.py` emits (`"" `, `" *"`, `" stop *"`). The mutation criteria can fail because the code they mutate is new in this ticket.
- Item 6: 110 LOC, one unit.

## Verdict
verdict: READY
