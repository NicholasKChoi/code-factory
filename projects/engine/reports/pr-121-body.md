## Summary
A `needs_spec` standalone row can either wait (on the owner or on a re-spec) or be ready for spec-gate. `scripts/next.sh` decided this by comparing the highest ticket report number with the highest spec-gate report number. Each report kind kept its own counter, so after an owner-answer re-spec or two re-specs between gates, the ticket counter could stay ahead even after a newer gate bounced the row. The pick then reported a forced `run` for a row that was really waiting, and drive passes spun.

Reports of one id now share one counter across agents: a new `reports/<id>-<agent>-<n>.md` takes `n` one above the highest `n` of any report of that id, so a higher `n` always means a newer report. The rule now lives in `scripts/next.sh` and has tests:

- `next.sh <PROJECT_DIR> report <id> <agent> [count]` prints the next report path, or `count` paths with consecutive `n`. It only reads and creates nothing.
- `next.sh <PROJECT_DIR> gaps <id>` prints the latest spec-gate report while no ticket report of the id is newer, and prints nothing otherwise.
- The pick's re-gate check uses the same order rule, so for any row with both report kinds, exactly one of "awaits spec-gate" and "gate gaps are unfolded" holds.

The manager takes every launch prompt's report path from `report`. The parallel research launches for one id take distinct paths from one count-form call. When the call fails, those agents are not launched and the manager logs an `issue:`; it never picks `n` by hand. An owner answer to a `needs_spec` ticket first runs `gaps` and re-specs with the answer and that gate report's Gaps together, so the same gaps no longer bounce the re-spec again. If `gaps` fails, that ticket gets no re-spec on that pass.

Failure behavior: bad arguments (an unknown subcommand, a missing, empty, or extra argument, an id or agent with `/`, a count that is not a positive integer) exit 2 with a stderr message and empty stdout. The one-argument pick form keeps its output and exit codes.

Non-goals: no renaming or renumbering of existing reports and no migration. An id's existing per-kind numbers stay, and its next report numbers past all of them. No change to `scripts/drive-loop.sh` or the other picks.

Fixes #113

## Merge risk
**medium** - changes the `scripts/next.sh` CLI (new subcommands) and the report-path contract every launch prompt uses, both backward-compatible (report names keep their form and readers still take the highest `n`); a revert undoes it, no `criticalPaths` symbol is touched.

## Review focus
- [`scripts/next.sh:78-108`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-3bc43e7e8d97e8b0f8dc9e56de5f271eaeec7e6db8036e9bfd643fd6ece354e7R78-R108) - a slip in the report-name match or the newer-than comparison sends a needs_spec row waiting on the owner to a forced `run` (the drive pass spins), keeps a re-specced row from spec-gate, or hands an agent an `n` that already exists - check the kind group only matches the id's own reports and `awaits_gate` compares numbers across kinds - pinned by [`tests/acceptance/test_next.py`: test_shared_counter_sequence_routes_pick_and_gaps_together](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R186-R210) and [`tests/acceptance/test_next.py`: test_report_numbers_past_every_kind_of_the_id_only](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R131-R149)
- [`commands/manage.md:157-170`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R157-R170) - every agent launch now depends on a successful `report` call; if the call is skipped or its paths are reused across a parallel same-agent set, two agents write one report path, and a failing call stops those launches - check the count-form exception and the no-launch rule - pinned by [`tests/acceptance/test_manage_next_calls.py`: test_manage_holds_every_required_call_and_rule_in_its_section](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-c2411adce7e8b5dd99c68fe17748172caeefb9988d03de6c809b1a3cb0e52a70R64-R65)
- [`commands/manage.md:478-489`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R478-R489) - if the owner-answer re-spec drops the gate Gaps `gaps` names, the re-spec bounces on the same gaps again - check the Gaps travel with the answer in one launch and a failed `gaps` runs no re-spec - pinned by [`tests/acceptance/test_manage_next_calls.py`: test_manage_holds_every_required_call_and_rule_in_its_section](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-c2411adce7e8b5dd99c68fe17748172caeefb9988d03de6c809b1a3cb0e52a70R64-R65)

## Reviewer guide
Reviewable change: +117/-31 LoC (excluded: tests, CHANGELOG)
- [`scripts/next.sh`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-3bc43e7e8d97e8b0f8dc9e56de5f271eaeec7e6db8036e9bfd643fd6ece354e7) - argument checks for the `report` and `gaps` subcommands, plus one name rule and one order rule (`numbered`, `latest`, `awaits_gate`) shared by `report`, `gaps`, and the re-gate pick; the old per-kind `last` helper is gone. Verify the one-argument form behaves as before and the subcommands skip the discovery and board reads.
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - Files takes report paths from `report` (with a count form for one parallel set, and no launch on failure); the research launches and the simplify brief do the same; Owner answers runs `gaps` and folds the Gaps into the one re-spec; Re-spec route points to that rule; the Mode `next` note says what "newer" means. Verify no step still picks `n` by itself.
- [`references/common.md`](https://github.com/NicholasKChoi/code-factory/pull/121/files#diff-13017eaa91bc3317991224344a13a3a941074f504a63c721c2121dc5aae6eea4) - Reports: `n` is the number the manager gives, and when that path exists, the fallback is one above the highest `n` of any report of the id.

## Invariants and scope
No path opens, un-drafts, or merges a PR; the new subcommands only read `reports/`. Report file names and the state dir layout are unchanged, so no migration is needed. `scripts/drive-loop.sh` still calls only the one-argument form. The allow rule for `next.sh` with any arguments already exists. The separate stale-body counter (`pr-<n>-stale-body-<k>.md`) is unchanged.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #121
