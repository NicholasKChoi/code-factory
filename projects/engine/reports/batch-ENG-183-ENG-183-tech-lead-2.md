# Tech-lead report: ENG-183

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/256 - base main - new - head d3296c27a8814ce5f51ebaacf15796142add25e1

## Merge risk
**medium** - adds a flag to the `allow.sh` CLI (public surface), backward-compatible, and a revert undoes it; touches no `criticalPaths` symbol.

## Review focus
- `scripts/allow.sh:93-96` - a `--print` that drifts from what a normal run grants, or that writes a settings file, would make the upgrade check name the wrong missing rules - check the print sits after `rules` is fully built and before any write - pinned by `tests/acceptance/test_allow.py`: test_print_lists_exactly_the_rules_a_normal_run_adds

## Reviewed
`origin/main...eng-183-allow-rules-single-source`: 8 files, +97/-58 (scripts and commands +44/-39). The `--print` block sits after the group flags extend `rules` and before any write. No invariant violation, irreversibility, or security issue was found.

## Notes
- The `upgrade.md` prose steps are not covered by tests, and repo rules forbid wording tests. Review covered them.
- `--print` still runs `locate.sh` and `cd`s into the repo first, so it needs a git repo. This is harmless.

## Verdict
verdict: OPENED
pr: ENG-183 256 d3296c27a8814ce5f51ebaacf15796142add25e1 new
