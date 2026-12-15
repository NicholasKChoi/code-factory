# ENG-238: Give the manage.md size cap real headroom

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 10 (`tests/acceptance/test_load_budget.py`: the `MANAGE_LIMIT` value and its comment, the text of the `budget_failure` message)
- **Depends on**: ENG-233, ENG-234, ENG-236, ENG-237
- **On merge**: none
- **Source**: BACKLOG.md item "The manage.md size cap (test_load_budget MANAGE_LIMIT) was set to the exact file size with zero headroom"

## Context

`tests/acceptance/test_load_budget.py` caps `commands/manage.md` with `MANAGE_LIMIT`, which was set to the file's size at the time, so every change that adds any text to the file, and every direct edit on main, fails the acceptance run (it broke main and several open PRs on 2026-12-15). The cap should guard against unbounded growth of a file every manager pass reads in full, not forbid each added line.

## Scope

Chore: no behavior the owner sees changes; the check still counts bytes and passes a file exactly at the limit, and no pre-existing test assertion is edited.

In `tests/acceptance/test_load_budget.py`:

- Set `MANAGE_LIMIT` to a round figure above the file's current size at the base, leaving real headroom (a few percent of the file, enough for several ordinary edits). The implementer picks the figure and records it, with the file's size, in the report.
- Rewrite the comment above `MANAGE_LIMIT`: the limit is not tied to the file's exact size; it is lowered only by a change that shrinks the file substantially (a split or trim), to a round figure that again leaves headroom; it is raised only by an owner decision.
- Fix the failure text in `budget_failure`: it says a change that grows the file must instead lower it, and that a split lowers the limit. That is untrue once there is headroom. The message still names the file, its size, and the limit (existing tests assert those three), and now says what to do when over: trim redundancy, or split content out of the file.

Docs searched (the guide, README, CLAUDE.md, the agent, command, pipeline, and reference prompts, and the code repo's source files) for the budget, `MANAGE_LIMIT`, "ratchet", and the test name: nothing at the base outside the test file states the ratchet rule. Ticket ENG-233 (not integrated) will write a guide subsection saying the limit is only lowered and that a growing change must shrink the file; that is false after this ticket, so it must be re-specced to the headroom rule before it runs. It is not edited here.

**Out of scope:** trimming `commands/manage.md`; budgets for other files; `budget_failure`'s byte counting.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `test_manage_md_is_within_its_limit` passes with `commands/manage.md` unchanged, and `MANAGE_LIMIT` is strictly greater than the file's byte size at the base, by a margin the report states.
- [ ] Pre-existing tests in the file keep their assertions, including that an over-limit file's message names the file, its size, and the limit.
- [ ] No INVARIANTS.md regressions

## Open questions

none
