# Tech-lead gate: batch ENG-135-ENG-135

## Decision

PASS: one draft PR opened. No blockers, no untested hotspots.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/200, base `main`, **new**, head `6223c016994b8b2463652a68464ed051e507da80` (branch `eng-135-loop-start-discovery-drained`). Draft; title `feat: Run discovery at drive-loop start and start no session on a drained pick`; body set (`body #200 rewritten`).

### Merge risk
**high** - new concurrency: a repo-wide discovery flock in the per-user state dir now serializes loop-start discovery across every project's drive loop.

### Review focus
- [`scripts/drive-loop.sh:358-402`](https://github.com/NicholasKChoi/code-factory/pull/200/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R358-R402) - if the flock descriptor leaked into the session or stayed open into the passes, a process the session left running could hold the repo's discovery lock, and every other project's loop would silently skip discovery from then on - check that fd 8 is closed for the `run_claude` call and on every path out of the function - pinned by [`tests/acceptance/test_drive_loop.py`: test_discover_session_env_lock_owner_and_flock_window](https://github.com/NicholasKChoi/code-factory/pull/200/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR896-R909)
- [`scripts/next.sh:186-257`](https://github.com/NicholasKChoi/code-factory/pull/200/files#diff-3bc43e7e8d97e8b0f8dc9e56de5f271eaeec7e6db8036e9bfd643fd6ece354e7R186-R257) - a `drained` printed while an answered board item or an untagged item with a free slot remains would leave a lean loop starting no session, so the owner's answer is never routed - check each condition in `movers()` and the `free` parse (`0` and a missing board are not a free slot) - pinned by [`tests/acceptance/test_next.py`: test_lean_drains_only_when_nothing_a_pass_can_act_on_remains](https://github.com/NicholasKChoi/code-factory/pull/200/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R293-R321)
- [`scripts/drive-loop.sh:405-415`](https://github.com/NicholasKChoi/code-factory/pull/200/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R405-R415) - a `noplugin` discover stop that still reached the pass loop or the queued-answer restart would spin re-execs on a broken install - check that `passes=no` with `status=1` skips the pass loop, the pass-cap line, and the restart - pinned by [`tests/acceptance/test_drive_loop.py`: test_noplugin_discover_session_stops_the_loop](https://github.com/NicholasKChoi/code-factory/pull/200/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR976-R988)

## What I reviewed

- Range `50031185314b4038fbb88cf39572896798d2edcb...6223c016994b8b2463652a68464ed051e507da80` (origin/main...eng-135-loop-start-discovery-drained), 3 commits: d167638, 39899f8, 6223c01.
- 10 files, +532/-58 in total. Reviewable: +169/-39 across scripts/drive-loop.sh, scripts/next.sh, scripts/pass-context.sh, commands/manage.md, pipelines/discovery.md, and docs/guide.md. Excluded: acceptance tests (+351/-19) and CHANGELOG.md (+12).
- Checked against the invariants:
  - Merging stays gated: no new gh pr create, ready, or merge call.
  - Rules agree across agents: no remaining `check discovery` or "scanner group" in agents/, commands/, pipelines/, references/, docs/, or scripts/.
  - Plugin paths stay portable: the new prompt text uses no absolute paths.
  - State upgrades are never skipped: the new lock file lives in the per-user state dir, outside the factory state, so no migration is needed.
- Open questions: PROJECT.md has none, and the ticket's cap-checkpoint drop was confirmed by the owner (Re-spec 2).
- Traced in drive-loop.sh: the yield check before discovery; every exit path out of `discover_at_start` (fd 8 is closed on each); the `noplugin` path (status 1, so the restart check is skipped and the EXIT trap releases the manager lock); and `set -e` safety of `[[ $passes == yes ]] && for ...`.
- Issue line: `Refs #132`. ENG-136 (spec_ready, live) also names issue #132 and depends on ENG-135, so ENG-135 does not carry `Fixes`.
- Stack check: a single member on origin/main, and the diff holds only this task's commits.

## Non-blocking notes

- Until ENG-136 lands, the bot's hourly discovery trigger can still run a `manage discover` for one project while another project's loop runs loop-start discovery. The two scans could overlap on the repo-level `discovery.json`. The same race existed before this change between two projects' passes, and the ticket leaves it out of scope.
- A lean loop now runs one pass whenever `openPRs` is non-empty, which is commonly the case while PRs wait on human review. That pass usually changes nothing, so the loop stops after it. The cost is one session per lean loop start, compared with one session on every `drained` before this change.
