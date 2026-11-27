# ENG-164: Give each agent's scratch files their own subdirectory

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents (`references/**`, `agents/**`; the scratch-file rule is stated in more than one file); Merging stays gated and Plugin paths stay portable (`agents/**`; the change adds no PR step and no absolute plugin path)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (prompt prose in `references/common.md`, `agents/research.md`, `agents/suite.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #220

## Context

`references/common.md` (Shell commands) tells agents to put scratch files in "the scratchpad directory from your environment or a dir in your checkout", with no per-agent or per-ticket name, so two parallel implementers working different tickets wrote the same file in one shared scratchpad and collided (seen in a game-mvp run). This changes no behavior the owner sees; it is a prompt rule change.

## Scope

- `references/common.md`, the "For scratch files" bullet under Shell commands: scratch files go in a subdirectory of the scratchpad directory (or of the dir in the checkout) named for the agent and the ticket (or batch/PR id) it works on, created before use; a scratch file is never written at the scratchpad root or by a bare relative path. State the fallback when no scratchpad directory is set, consistent with the `$TMPDIR`-often-unset note already there.
- Other statements of the same rule, searched over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` (examples, not a closed list; edit each that states where scratch files go): `agents/research.md` (the high-effort row naming "your scratchpad directory") and `agents/suite.md` step 4 (log under `<scratchpad>/suite-<batch>.unit.log`, with a `suite-<batch>` dir fallback). Each must agree with the common.md rule; suite.md's batch-named path may stand if it already satisfies the rule, but the two statements must not contradict.
- `agents/review.md` (the `inspect.cjs` and screenshot "scratch dir") means the scratch checkout, not the scratchpad; leave it unless the search shows it reads as the scratchpad.
- `CHANGELOG.md` `## Unreleased`: add an entry.

**Out of scope:** any script (no `scripts/` change, so no new test: tests must not assert prompt wording); mutation-check scratch checkouts (`checkout.sh scratch`), which are a different mechanism; enforcing the rule mechanically.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` states that scratch files live in a subdirectory named for the agent and the ticket (or batch or PR id), and never at the scratchpad root or a relative path, so two agents on different tickets cannot write the same path.
- [ ] No agent, command, pipeline, or reference file states a scratch location that contradicts that rule (a bare scratchpad-root path); `agents/research.md` and `agents/suite.md` agree with it.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the rule.
- [ ] No test added or edited asserts prompt wording; existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none
