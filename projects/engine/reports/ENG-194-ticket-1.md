# ENG-194 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-194-lint-sibling-overlap-warning.md`

Summary: Bug, component scripts, Milestone none, Priority medium, Risk standard, about 60 lines, no dependencies. Adds a `sibling-overlap` warning to `scripts/ticket-lint.py`. It is active with `--graph`: it compares a ticket's Scope paths with those of other open tickets in the same directory, and skips pairs linked by `Depends on`, directly or indirectly. It also puts the rule in `agents/ticket.md` (Explore) and adds `--graph` to the two Rework and re-spec lint calls in `commands/manage.md`. Without that, the issue's goal of catching a re-spec that adds an overlap cannot work, because those calls run without a graph. Criteria cover: the warning fires, direct and indirect dependency, done and no-row siblings, different files and Out of scope paths, no `--graph`, and a single-ticket lint. A regression test fails at the base.

Root cause is in Context: the Depends-on rule is judgment only, the lint never compares tickets, and the manager's re-lint calls pass no graph.

Diagrams: none (single-component).
Open questions: none. Overlap with other tickets: none found (ENG-188 and the other open tickets do not name `scripts/ticket-lint.py`).

Notes:
- Context asserts the `agents/ticket.md` rule and the script match the issue. The issue text was read via `gh issue view 262`.
- Lint result: no errors. One `review-only` warning stands, on the criterion about `agents/ticket.md` and `commands/manage.md`. Both are prompt text no test can run.
- The `Docs:` line names `agents/ticket.md` Explore, the only doc that states the rule.
- Not run: no scratch checkout was needed.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-194-lint-sibling-overlap-warning.md
risk: standard
questions: 0
