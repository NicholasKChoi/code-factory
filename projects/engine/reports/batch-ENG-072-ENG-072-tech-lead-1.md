# Tech-lead: batch ENG-072-ENG-072

## Decision

PASS: no blockers and no untested hotspots. Opened a stacked draft PR.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/121 - base `main` - **new** - head `35d1a7f18912c66a04e6e6f22654d4f79760dc5e` (draft; body set by PATCH and confirmed)

### Merge risk
**medium** - changes the `scripts/next.sh` CLI (new subcommands) and the report-path contract every launch prompt uses, both backward-compatible (report names keep their form and readers still take the highest `n`); a revert undoes it, no `criticalPaths` symbol is touched.

### Review focus
- [`scripts/next.sh:78-108`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-3bc43e7e8d97e8b0f8dc9e56de5f271eaeec7e6db8036e9bfd643fd6ece354e7R78-R108) - a slip in the report-name match or the newer-than comparison sends a needs_spec row waiting on the owner to a forced `run` (the drive pass spins), keeps a re-specced row from spec-gate, or hands an agent an `n` that already exists - check the kind group only matches the id's own reports and `awaits_gate` compares numbers across kinds - pinned by [`tests/acceptance/test_next.py`: test_shared_counter_sequence_routes_pick_and_gaps_together](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R186-R210) and [`tests/acceptance/test_next.py`: test_report_numbers_past_every_kind_of_the_id_only](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R131-R149)
- [`commands/manage.md:157-170`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R157-R170) - every agent launch now depends on a successful `report` call; if the call is skipped or its paths are reused across a parallel same-agent set, two agents write one report path, and a failing call stops those launches - check the count-form exception and the no-launch rule - pinned by [`tests/acceptance/test_manage_next_calls.py`: test_manage_holds_every_required_call_and_rule_in_its_section](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-c2411adce7e8b5dd99c68fe17748172caeefb9988d03de6c809b1a3cb0e52a70R64-R65)
- [`commands/manage.md:478-489`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R478-R489) - if the owner-answer re-spec drops the gate Gaps `gaps` names, the re-spec bounces on the same gaps again - check the Gaps travel with the answer in one launch and a failed `gaps` runs no re-spec - pinned by [`tests/acceptance/test_manage_next_calls.py`: test_manage_holds_every_required_call_and_rule_in_its_section](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-c2411adce7e8b5dd99c68fe17748172caeefb9988d03de6c809b1a3cb0e52a70R64-R65)

## Reviewed

- Range: `fc8d420..35d1a7f` (origin/main merge-base = origin/main tip), 3 commits: e1f9ec6, 568b3fa, 35d1a7f.
- Files: scripts/next.sh (+73/-17), commands/manage.md (+40/-12), references/common.md (+4/-2), CHANGELOG.md (+16), tests/acceptance/test_next.py (+131/-2), tests/acceptance/test_manage_next_calls.py (+84). Reviewable logic +117/-31.
- Stack check: a single member on `main`; its diff holds only this task's commits.
- Dependency ENG-073 is `integrated` (PR 119), and `scripts/allow.sh` at the base already has `Bash(bash $scripts/next.sh *)`, so the new subcommand calls need no new permission.
- Invariants: Merging stays gated (no gh, push, or merge path added; the subcommands only read `reports/`). Rules agree across agents (I grepped agents/, commands/, pipelines/, references/ for per-kind "next free n": only tech-lead's stale-body `<k>` remains, a separate series the ticket excludes; debugger and review defer to common.md Reports). Plugin paths stay portable (every new call uses `${CLAUDE_PLUGIN_ROOT}`). State upgrades: names and layout are unchanged, so no migration is needed.
- Pick equivalence: `latest()` returns -1 instead of the old `last()`'s 0 when a kind has none; `ticket > spec-gate` gives the same result as before on every per-kind name set, so drive-loop's one-argument pick is unchanged on legacy state.
- Issue line: only ENG-072 names `GitHub issue #113` (still open), so `Fixes #113`.
- Hotspot pinning: I read the assertions. The sequence test fails if `awaits_gate` flips or if `report` counts per kind. The report table fails on per-kind counting, string compare, or prefix-id leaks. The manage text test fails per item when a rule is removed or moved to another section.

## Non-blocking notes

- `report` accepts any agent string without `/`, including uppercase or digits (`report ENG-1 Ticket`). That name would not match the counted kind form `[a-z][a-z-]*`, so repeated calls return the same `n`, and the agent's "path exists" fallback could not move past it. The manager only passes lowercase agent names today; validating `<agent>` against the kind form would close it.
- The ticket says no id scheme gives a lowercase `-` extension, but the state dir already has ids like `backlog` and `backlog-triage`. `backlog-triage-research-4.md` parses as id `backlog` with kind `triage-research`, so `report backlog research` would skip ahead to n=5. Only the numbering jumps; nothing is overwritten or misrouted (`gaps` and the pick read only ticket and spec-gate kinds of ticket ids).
- A legacy needs_spec row whose per-kind numbers are already misordered still gets one forced `run` (one extra spec-gate) before it self-corrects, as the ticket accepts.
- The PR body has no "Generated with Claude Code" line, because the stack footer must run to the end of the body (same as earlier PRs, e.g. #119).
- PR body input file: /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/pr-121-body.md.

## For the manager

Record ENG-072: pr=121, branchTip=35d1a7f18912c66a04e6e6f22654d4f79760dc5e, pushed new (no earlier origin branch). Merge risk medium.
