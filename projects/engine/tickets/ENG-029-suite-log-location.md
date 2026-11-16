# ENG-029: Name where the suite agent writes its unit log

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 5 (agents/suite.md step 4 wording; prompt text, no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "Suite writes its unit log to the scratchpad, not worktreeRoot" (GitHub #47), discovery standalone 2026-11-15

## Context

`agents/suite.md` step 4 says "teeing output to a log" with no location, so each suite run picks its own path. Loose `suite-<id>*.log` files now sit directly under `$FACTORY_DIR/<worktreeRoot>/` (for example `suite-ENG-002.unit.log`, `unit-suite.log`), a directory that holds only checkouts and that `checkout.sh clean` and `scratch` judge entry by entry. The log cannot go inside the scratch checkout either: step 5 treats a dirty `git status --porcelain` as a CI failure, and an untracked log would trip it.

## Scope

- `agents/suite.md`, step 4: state the log's location as a file in the scratchpad directory from the agent's environment (the rule in `references/common.md`, Shell commands: "For scratch files use the scratchpad directory"), named after the batch so concurrent runs do not collide. State that it is never written under `worktreeRoot` or inside the scratch checkout.
- Grep `agents/`, `commands/`, `pipelines/`, and `references/` for other statements of where the suite's log lives or that the suite writes under `worktreeRoot`; fix any that disagree. Examples to check: `commands/manage.md` and `pipelines/*.md` mentions of the suite gate.
- Add a line to `## Unreleased` in `CHANGELOG.md`.
- This changes no behavior the owner sees; the suite verdict and report format are unchanged.

**Out of scope:** deleting the existing stray logs under the state dir's `worktrees/` (gitignored, owner-local); changing `checkout.sh`; any change to the suite's classification or report.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `agents/suite.md` step 4 names the scratchpad directory as the log's location and says the log is never under `worktreeRoot` or inside the scratch checkout.
- [ ] The named log path is distinct per batch, so two suite runs do not write the same file.
- [ ] No statement in `agents/`, `commands/`, `pipelines/`, or `references/` places the suite log anywhere else.
- [ ] `agents/suite.md` still refers to plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`, and the suite's verdicts, classifications, and report sections are unchanged.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
