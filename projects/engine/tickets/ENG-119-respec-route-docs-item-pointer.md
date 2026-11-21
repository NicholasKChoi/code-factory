# ENG-119: Re-spec route points at the Proposed docs item filing step

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`commands/**` matches `commands/manage.md`: the Re-spec route must agree with `pipelines/standalone.md` `## ticket` and `agents/ticket.md` on when `## Proposed docs item` is filed)
- **Unverified assumptions**: none
- **LOC estimate**: 5 (one sentence in `commands/manage.md` Re-spec route, one CHANGELOG bullet; prose only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "`commands/manage.md` Re-spec route has no pointer to the `## Proposed docs item` filing step" (review of ENG-116)

## Context

`agents/ticket.md` has a Bug re-spec report `## Proposed docs item` when the ticket's `Docs:` line is `none`, and `pipelines/standalone.md` `## ticket` makes the manager file each one as a `(docs)`-tagged BACKLOG.md bullet after any Bug ticket agent returns, "including the debug CONFIRMED launch and a re-spec". `commands/manage.md` Re-spec route, the section the manager follows when it re-specs, says nothing about it, so a manager that follows only that section (the usual path after a gate bounce, which is not the standalone `ticket` stage) can skip the filing. The change is prose only: no script, test, or migration is affected. Behavior the owner sees does not change; the rule already exists and the Re-spec route just omits it.

## Scope

Pre-existing tests keep their assertions (no code changes).

1. `commands/manage.md` Re-spec route: where the re-spec is launched or continued and the ticket agent returns, add a statement that for a Bug ticket the manager files each `## Proposed docs item` in the agent's report as `pipelines/standalone.md` `## ticket` says, and that this applies to a re-spec that continues the earlier agent with SendMessage as well as one that relaunches it. Examples of where to look: the paragraph that starts "Then re-spec it with the findings" and ends at the `ticket-lint.py` format-fix sentence. Place it so it reads before the spec check runs, and say it applies once per returned report (a lint format-fix resend that returns the same report is not a second filing; the match rule in Backlog intake already prevents a duplicate bullet).
2. Doc check: grep `commands/manage.md` and `pipelines/*.md` for other places that describe a ticket agent returning for a Bug (the debug CONFIRMED launch in `pipelines/debug.md` already points at standalone.md); fix any that state when the filing happens differently from standalone.md. Leave standalone.md as the one place that states the rule; manage.md points at it and does not restate the bullet format.
3. `CHANGELOG.md` `## Unreleased`: one entry for the pointer.

**Out of scope:** changing what `agents/ticket.md` reports; the filing rule itself or the BACKLOG.md bullet format; `ENG-117`'s sections of `commands/manage.md` (Manager lock, Question board, Load state), which this ticket does not touch.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/manage.md` Re-spec route says that after a ticket agent returns from a re-spec of a Bug ticket, each `## Proposed docs item` in its report is filed per `pipelines/standalone.md` `## ticket`, for both the SendMessage continuation and the relaunch. Prose only, so there is no test; review's reading of the section checks it names the standalone.md step and does not restate the bullet format. Prose-only scenario: a Bug re-spec whose report carries a `## Proposed docs item`; the base Re-spec route gives the manager no instruction to file it, the changed one does.
- [ ] The Re-spec route statement and `pipelines/standalone.md` `## ticket` do not contradict each other on when the filing happens or what is filed.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the pointer.
- [ ] Pre-existing tests keep their assertions and pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
