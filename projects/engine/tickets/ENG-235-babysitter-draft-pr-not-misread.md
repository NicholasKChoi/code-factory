# ENG-235: Make the babysitter's draft-PR check unambiguous so it classifies a red draft PR

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: the haiku-model babysitter reads a rewritten step 1 as "a draft PR is the expected state" (only a real run shows it; no test can fake the model)
- **LOC estimate**: 10 (agents/babysitter.md step 1 rewording; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "(standalone bug) Babysitter stops on a draft PR instead of classifying the failure" (owner via session, 2026-12-15)

## Context

The babysitter exists to watch open draft PRs, yet on #316 (2026-12-14 12:13) and #317 (2026-12-15 10:58), both open drafts with a failed required check, it stopped at step 1 instead of reading the log and classifying the failure. The cause is in `agents/babysitter.md` Tick step 1: it asks for `gh pr view <n> --json state,isDraft,headRefOid` and then says "Not open, not a draft, or a head SHA different from the expected one: report it and stop." The stop list is written as negations of the field names, and the only field it names is `isDraft`, so a haiku-effort-low reader takes `isDraft: true` as the stop condition. The fix is prose only (no script, migration, or code a test can run), and no test or gate catches it because no test runs the agent; the factory has no other place with this wording (`grep "not a draft"` over `agents/`, `commands/`, `pipelines/`, `docs/`, `README.md` finds only this line). The original transcripts of #316 and #317 were not read, so the misreading is inferred from the wording, not observed.

Docs: `docs/guide.md` (babysitter row of the agents table: "classifies a red CI run")

## Scope

- `agents/babysitter.md` Tick step 1: restate the precondition as the expected state followed by the stop rule, and name the field values. A draft (`isDraft` true), an `OPEN` state, and a head SHA equal to the expected one are the normal case, and the tick goes on to step 2. Stop and report only when the state is not `OPEN`, or `isDraft` is false, or the head SHA differs from the expected one. Give each stop reason its own report text so the manager can tell them apart, with a short statement that a draft PR is what this agent watches. Keep the existing behavior that a PR that is no longer a draft is reported and not babysat.
- Check the other statements of "draft" in `agents/babysitter.md` (the frontmatter description, "one open draft PR") agree with the reworded step; edit only if they now disagree.
- No doc changes: the rewording keeps the agent's behavior, so the docs that describe the babysitter stay true.

**Out of scope:** the launch side in `commands/manage.md` and `scripts/ci-wait.sh`; whether a PR that Auto-merge un-drafted should be babysat (this keeps today's stop on a non-draft); ENG-234 (open-PR pass for milestone PRs) and the BACKLOG item on inherited-red-base reruns; any change to the model or effort in the frontmatter.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose only: the implementer's report quotes the base step 1 (file and base SHA) and the changed step 1. Scenario A: `gh pr view` returns `state: OPEN`, `isDraft: true`, and `headRefOid` equal to the expected SHA, with a failed required check. The changed prose directs the agent to continue to step 4 (read the failed log and classify), where the base prose lets it stop on "a draft". Review checks the quote against this scenario.
- [ ] Scenario B, same record with `isDraft: false`: the changed prose still directs the agent to report and stop, naming "no longer a draft" as the reason. Scenarios with a closed or merged state and with a head SHA that differs each stop with their own named reason.
- [ ] The changed step states each stop condition as a field value (`state` not `OPEN`, `isDraft` false, SHA mismatch), not as a negated phrase, and states that a draft PR is the expected case.
- [ ] No other statement in `agents/babysitter.md` contradicts the reworded step.
- [ ] No INVARIANTS.md regressions

## Open questions

none
