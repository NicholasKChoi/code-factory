# ENG-077: Reject a `next.sh report` agent name the counter never counts

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: none (Merging stays gated has a matching `scripts/**` path but guards PR calls, which this change does not touch)
- **Unverified assumptions**: none
- **LOC estimate**: 8 (scripts/next.sh argument check and header comment; one acceptance test)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item from the ENG-072 tech-lead review: `report <id> <agent>` accepts an agent name with uppercase or digits

## Context

`scripts/next.sh report <id> <agent>` prints `reports/<id>-<agent>-<n>.md` paths with `n` one above the highest counted report of the id. The counter (`numbered` in the embedded Python) only counts names whose kind is a lowercase letter then lowercase letters and `-`. An agent name outside that form (uppercase, digits, a leading `-`) yields a path the counter never counts, so after the report is written the next call returns the same `n` and a later report can overwrite it. This is a Chore: valid calls behave as before.

The `backlog` / `backlog-triage` ids numbering note is by design and needs nothing.

## Scope

- `scripts/next.sh`: in the argument validation that already exits 2 for an empty id or agent or one holding `/`, also reject, for the `report` subcommand, an `<agent>` that is not in the counted kind form. Same exit code and stderr style (message names the bad agent), empty stdout. The `gaps` subcommand has no agent and is unchanged.
- `scripts/next.sh` header comment: the exit-code paragraph says an agent is rejected only when empty or holding `/`; update it to state the counted form.
- One acceptance test in `tests/acceptance/test_next.py` (class `NextTest`) for the `report` rejection.
- Grep `agents/`, `commands/`, `references/`, `pipelines/` for callers of `next.sh report` and confirm each passes an agent name in the counted form (all current agent names are lowercase with `-`); fix any that does not.
- `CHANGELOG.md` `## Unreleased` entry.

**Out of scope:** the id's own form (ids such as `ENG-001` and `batch-...` stay accepted), changing the counter regex, the `backlog` / `backlog-triage` numbering.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `next.sh <PROJECT_DIR> report <id> <agent>` exits 2 with a stderr message naming the agent and empty stdout when `<agent>` is outside the counted form. The test covers at least an uppercase name and a name with a digit, and fails if the check is removed.
- [ ] An agent name in the counted form, including one with `-` (such as `spec-gate`), still prints the next path with the same numbering as before; a test covers a hyphenated name.
- [ ] Existing `next.sh` tests keep their assertions.
- [ ] The `next.sh` header comment states the accepted agent form and no longer says only empty or `/` is rejected.
- [ ] No INVARIANTS.md regressions

## Open questions

none
