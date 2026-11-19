# ENG-105: Make next.sh read a backlog tag anywhere in a bullet's first line

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`next.sh` must read BACKLOG.md items the way `commands/manage.md` Backlog intake states the rule)
- **Unverified assumptions**: none
- **LOC estimate**: 10 (`scripts/next.sh` item parsing and its comment)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #152 (BACKLOG.md item, discovery standalone 2026-11-18)

## Context

`scripts/next.sh` finds backlog items with the regex `^- \(([^)]*)\)` (the `items = re.findall(...)` line in the main body), so it sees a tag only at the very start of a bullet. `commands/manage.md` "Backlog intake" says the tag is "written at the start of the bullet; a tag elsewhere in its first line counts too". A bullet such as `- [follow-up ENG-12] (standalone bug) ...` (a marker before a later-written tag, which Backlog intake itself prescribes) is therefore missed: `next.sh` prints `continue` or a later pick instead of `run`/`debug item`, and a drive pass skips work it can see.

The issue's literal case, a tagged item written with no `- ` bullet, is not a defect: Backlog intake says BACKLOG.md holds "one bullet per item", and the bot (`bot/intake.py`) writes bullets, so an unbulleted line is not an item. The same reader mismatch (tag position) is the real cause and is what this ticket fixes. The discovery report named in the item (`discovery/standalone-2026-11-18-9.md`) is not present in the state dir, so the evidence above comes from reading `scripts/next.sh` and `commands/manage.md` at `origin/main`. Existing tests (`tests/acceptance/test_next.py`) only write leading-tag bullets, which is why none caught this.

Other readers of the tag: `pipelines/standalone.md` and `pipelines/docs.md` pull "tagged items" by reasoning from the manage.md rule, so they already follow the documented position; `next.sh` is the one script that restates it.

## Scope

- `scripts/next.sh`: replace the leading-tag regex so an item is a line starting with `- ` and its tags are the known tags (`milestone`, `standalone bug`, `standalone chore`, `debug`, `docs`) written in parentheses anywhere on that line. Only the bullet's first line counts, so a tag on a continuation line, or on a line with no `- ` bullet, is not an item. Downstream rules (3 `debug item`, 5 tagged count and its `why` text) keep their behavior, counting each tagged bullet once. Update the comment above the parse, which restates the old leading-only rule. Check the header comment for the same statement.

**Out of scope:** accepting lines without a `- ` bullet (the documented format forbids them); changing the BACKLOG.md format, `commands/manage.md`, or the bot's intake; adding `milestone` or untagged handling beyond what rules 3 and 5 already do.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A BACKLOG.md bullet with a `[follow-up <id>]` marker before its `(standalone bug)` tag makes `next.sh` print `pick: run` with `forced: yes`; a regression test in `tests/acceptance/test_next.py` covers it and fails at the base. The same test (or a sibling row) covers a `(debug)` tag placed after other text in the first line picking `debug item`.
- [ ] Tags found only on a continuation line of a bullet, or on a line with no `- ` bullet, do not make `next.sh` pick `run` or `debug item`; a test covers each case, with the tag otherwise one that would pick if it counted.
- [ ] Leading-tag bullets and untagged bullets behave as before: pre-existing tests in `tests/acceptance/test_next.py` keep their assertions and pass.
- [ ] Lean mode (`next.sh <PROJECT_DIR> lean`) treats a non-leading tag the same way as a leading one (deferring `debug`, picking `run`); a test covers it.
- [ ] The comment in `scripts/next.sh` that states how items and tags are read matches the end state; no other doc states leading-only.
- [ ] `commands.lint` passes (`bash -n` and shellcheck on `scripts/next.sh`).
- [ ] No INVARIANTS.md regressions

## Open questions

none
