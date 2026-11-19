# Tech-lead: batch ENG-108-ENG-108

## Decision

No blockers, no untested hotspots. Draft PR opened.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/163 - base `main` - new - head 2bd1ed511e1b30df67c280c2ed3ca4ad7f82886c

### Merge risk
**high** - changes the `checks-evidence.sh` argument contract (a non-backward-compatible CLI change; its one consumer, the manager's open-PR pass, is updated in the same diff) and so changes when an unattended pass may merge a PR.

### Review focus
- [`scripts/checks-evidence.sh:24-47`](https://github.com/NicholasKChoi/code-factory/pull/163/files#diff-46870f8dc3e1f8e913483f29004ae543fb3c281dd95bf7828bd4cf296fda1b88R24-R47) - this now decides whether an unattended pass merges: a GREEN accepted at the wrong head, or a missed fall-through to `ci-wait.sh`, would merge a PR whose current head never passed CI, or never merge one that did - check that only a GREEN at a current head equal to the recorded head skips the wait, and that an old-shape call (`... true`, `... false 2`) is rejected instead of being read as a bound - pinned by [`tests/acceptance/test_checks_evidence.py`: test_decisions](https://github.com/NicholasKChoi/code-factory/pull/163/files#diff-f9aec50053ae97b984410d720f2f193a1626090a091295e576a2c447550ca9eaR73-R112) and [`tests/acceptance/test_checks_evidence.py`: test_usage_errors_exit_2_without_calling_gh](https://github.com/NicholasKChoi/code-factory/pull/163/files#diff-f9aec50053ae97b984410d720f2f193a1626090a091295e576a2c447550ca9eaR164-R182)

## Reviewed

- Range: 5a7c99b..2bd1ed5 (2 commits: 4c9ddd0 fix, 2bd1ed5 test), merge base with origin/main 5a7c99b.
- Files: CHANGELOG.md, commands/init.md, commands/manage.md, docs/guide.md, scripts/checks-evidence.sh, scripts/merge.sh, templates/REPO.md, tests/acceptance/test_checks_evidence.py, tests/acceptance/test_merge.py.
- LoC: +102/-67 total; reviewable +29/-37 (excluding acceptance tests and CHANGELOG).
- Checked: invariants (Merging stays gated: no new merge path, Auto-merge conditions unchanged except the checks step now waits; Rules agree across agents: grep of agents/, commands/, pipelines/, references/, scripts/ finds no remaining `no-green` or 5-argument `checks-evidence.sh` call; State upgrades: no field/format change, no migration needed). origin/main moved by e87d311 (control.py only), which adds no caller of `checks-evidence.sh` or `no-green`. Hotspot pin verified: test_decisions pairs every non-counting GREEN with failing checks so a loosened match flips exit 1 to 0; usage rows cover both old shapes.
- Stack check: single member; its diff against origin/main holds only its own task. Issue line: only ENG-108 names GitHub issue #151, so `Fixes #151`.

## Non-blocking notes

- Rollout: a manager session that loaded the old `manage.md` text before the plugin checkout pulls this merge would call `checks-evidence.sh` with the old fifth argument; it now exits 2, which that text treats as not qualified (declined as checks-failed), so the PR waits for a later pass. Transient and fail-safe.
- Run logs written before this merge may hold `not auto-merged: no-green` lines; `merge.sh decline` reads them as a different class, so the first new decline for that PR is logged once more. Harmless.
- On merge (from ticket): update this state dir's REPO.md `babysit` comment to the new template wording.
