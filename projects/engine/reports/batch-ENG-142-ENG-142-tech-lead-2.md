# Tech-lead gate, batch ENG-142-ENG-142

Decision: OPENED. No blockers, no untested hotspots.

PR #198 https://github.com/NicholasKChoi/code-factory/pull/198 base main, new, head 6f104fdc443d63ab1e3f0b487da6006f7410e9ac

## Merge risk
**medium** - `scripts/allow.sh` is a permissions surface and gains one rule; it is backward-compatible, read-only in effect, and a revert undoes it.

## Review focus
- `scripts/allow.sh:63` - the rule lands in the unconditional group; moved under a flag, owners with no flags would still be denied in a drive pass - pinned by `tests/acceptance/test_allow_coverage.py`: test_code_repo_rule_is_in_the_base_group_and_written_to_settings
- `tests/acceptance/test_allow_coverage.py:13-17` - the lookahead that ends `rest` at the next mention; a wrong bound makes the first call read the second call's subcommand or bare-form - pinned by test_each_call_reads_only_its_own_text

## Reviewed
Range ecfbf536..6f104fd (2 commits), 5 files, +48/-6: CHANGELOG.md, commands/init.md, commands/upgrade.md, scripts/allow.sh, tests/acceptance/test_allow_coverage.py. code-repo.sh is read-only (git config / rev-parse, prints a path).

## Notes
- Invariants checked: rules agree across agents (upgrade.md and init.md both updated), merging gated (not touched), plugin paths portable. No migration needed (no REPO.md field or state format change).
- Preview check recorded: the permission checker evaluates the nested `$(...)` against allow rules.
