# ENG-206: Move the CI workflow's actions off the deprecated Node 20 runtime

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 3 (version pins of the two `uses:` lines in `.github/workflows/ci.yml`)
- **Depends on**: ENG-177, ENG-197
- **On merge**: none
- **Source**: BACKLOG item "fix the warning logs in the gha ci" (owner via session, 2026-11-29)

## Context

Every recent CI run on main logs one annotation: "Node.js 20 is deprecated. The following actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-python@v5". The runs pass; the pins only need to move to releases that target Node 24 natively. No other warning appears in the latest main run.

## Scope

- `.github/workflows/ci.yml`: raise the `actions/checkout` and `actions/setup-python` pins to a release of each whose manifest declares a Node 24 runtime. The implementer picks the versions and checks them in each action's repo.
- Changes no behavior the owner sees: the job steps, Python version, and test commands stay as they are. No doc names these pins (searched the README, the docs directory, and `.github`).

**Out of scope:** any other workflow change, bumping `python-version`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `check` job of the CI workflow passes on the PR, and its run page shows no Node.js deprecation annotation naming either action (the implementer records the run's annotations in the report).
- [ ] Both `uses:` pins target releases whose manifest declares a Node 24 runtime (the implementer records each action's version and runtime in the report).
- [ ] Pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
