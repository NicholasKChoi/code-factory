# Tech-lead report: ENG-240

Decision: no blockers and no untested hotspots. The draft PR is open.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/331, base `main`, new, head 722ab3cce0078e07302b95045cd59ec2700f5f85.

### Merge risk
**medium** - adds a CLI mode to `scripts/mutation-items.sh` and a gate step to the manager and review prompts, all backward-compatible; no `criticalPaths` symbol is touched and a revert undoes it.

### Review focus
- `scripts/mutation-items.sh:118-130` - the item-row match decides what counts as a row; a prefix or substring match would let an item at line 1 hide a missing item at line 12 and the gate would pass a gap - check the first-cell whole-match and the header/separator exclusion - pinned by `test_mutation_items_check.py`: test_item_cell_matches_the_whole_cell_not_a_prefix (lines 67-72)
- `scripts/mutation-items.sh:132-143` - the newest report is chosen by numeric `-<n>.md`; a lexical sort would compare the hash of `-9` instead of `-10` and report a false stale record or pass a real one - pinned by `test_mutation_items_check.py`: test_hash_comes_from_the_highest_numbered_report (lines 99-114)

## Reviewed

- Commit range: origin/main...722ab3c (3 commits).
- Files: `scripts/mutation-items.sh`, `agents/implementer.md`, `agents/review.md`, `commands/manage.md`, `docs/guide.md`, and the new `tests/acceptance/test_mutation_items_check.py`.
- Size: +337/-21 LoC overall, +161/-21 excluding the new test file.
- Invariants checked, no violation found:
  - Rules agree across agents: implementer, manager, and review all state the `check` call and the first-cell rule the same way.
  - Merging stays gated: no PR operation was added.
  - Plugin paths stay portable: every plugin path uses `${CLAUDE_PLUGIN_ROOT}`.
- No state-format change, so no migration is needed.
- The existing two-argument listing and its exit codes are untouched.

## Notes (non-blocking)

- The `commands/manage.md` step is prose with no test. It is a manager routing step, and the script it calls is tested.

## Verdict

verdict: OPENED
pr: ENG-240 331 722ab3cce0078e07302b95045cd59ec2700f5f85 new
