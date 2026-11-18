# Tech-lead gate: batch ENG-082-ENG-082

## Decision

PASS. I opened one draft PR. No blockers and no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/131: base `main`, **new**, head `91ccc75606a429e3c179956fd9220b920dea4395` (branch `eng-082-graph-rework-guard`)

### Merge risk
**medium** - adds a refusal to the `graph.sh set` CLI, which the manager calls on every rework transition. A revert fully undoes it.

### Review focus
- [`scripts/graph.sh:33-65`](https://github.com/NicholasKChoi/code-factory/pull/131/files#diff-bb9f6aca5528e36b9ab91db4654c35e5822752e99cfb071c3c74fbc6d09fed2fR33-R65) - if the awk section scan misreads a fence or a later non-history h2, it either blocks a legitimate rework (the manager stalls on the task) or accepts a stale ticked-out section (the guard does nothing) - check the fence open/close pairing and that only the last `## Rework N` / `## Re-spec N` decides - pinned by [`tests/acceptance/test_graph.py`: test_set_rework_checks_the_last_history_section](https://github.com/NicholasKChoi/code-factory/pull/131/files#diff-32471a22c929b5752e853da328ea1f07ff8db31c62e6439fe0bce04efc691aabR140-R172)

The PR body carries `Fixes #75`. ENG-082 is the only ticket that names GitHub issue #75.

## What I reviewed

- Range: `a5d6e8e...91ccc75` (merge-base with origin/main to the tip), 2 commits: 75c99dc and 91ccc75.
- Files: `scripts/graph.sh` (+37), `commands/manage.md` (+5/-3), `tests/acceptance/test_graph.py` (+60), `CHANGELOG.md` (+4). Total +106/-3. Hand-written logic is +42/-3.
- Invariants checked:
  - Merging stays gated: the diff adds no gh call.
  - Rules agree across agents: manage.md "Rework in place", the re-spec route, and babysit ESCALATE all match the guard. implementer.md and docs.md already tell the agent to tick each Required-fixes box, which the stale-section check relies on.
  - State upgrades: no REPO.md field or state format changes.
- Stack check: one member, and its diff against main holds only its own commits.
- I ran `tests/acceptance/test_graph.py` in the scratch checkout: 13 tests, OK.

## Non-blocking notes

- A `## Re-spec N` section stays a valid last section indefinitely. If a later gate bounces the task after a re-spec and the manager skips the new Rework section, the guard still accepts `rework`. The ticket specifies this behavior. A follow-up could require a Re-spec to be newer than the last implementer pass.
- When a `set` carries several `status=` arguments, the last one decides whether the guard runs. That matches how `apply` writes the cells.
