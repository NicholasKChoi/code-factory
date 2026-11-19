# ENG-108 ticket report 5 (Re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-108-checks-evidence-always-waits.md
Base: origin/main 5a7c99b (fetched).

## Summary

ENG-108 "checks-evidence.sh always waits on CI, whatever babysit is". This is a Bug in scripts, Risk high, about 30 LOC. It has no dependencies, and Source is GitHub issue #151 plus Q115. I folded in spec-gate-4's gap and both of its notes:

- **AC6 split.** The doc-wording half stays as it was. A new criterion replaces the "merge.sh accepts exactly the classes..." half: `merge.sh decline <project-dir> <pr> no-green` exits 2 with `unknown class` on stderr and prints nothing on stdout. A usage row in `tests/acceptance/test_merge.py` checks it, and that row fails at the base, where the class is accepted and the exit is 0. The existing decline tests keep covering every other class. Tagged (respec 2).
- **AC4.** It now names the exact old shapes: five arguments whose fifth is `true` or `false`, or six arguments (the four positionals, a babysit value, and a bound). Tagged (respec 2). At the base the script takes 5 or 6 arguments with the babysit value in slot 5. The new usage takes 4 or 5, so an old call fails either the argument count or the bound check.
- **Scope, manage.md babysit intro.** It now also names "PRs stay `in_review` until a human acts" as untrue and says to drop it. I confirmed the clause at the base in the commands/manage.md Mode babysit intro.
- **History.** I appended `## Re-spec 2 - 2026-11-18`. TASK-GRAPH.md is not edited.

## Checks

- The `unknown class` message exists at the base: merge.sh's `decline` validation calls `usage "unknown class: $class"`, which writes to stderr and exits 2. `no-green` is in `CLASSES` at the base, so the new row fails there.
- ticket-lint (with --graph and --spec origin/main): exit 0, no errors, no warnings.
- Spec-gate checklist self-check: skipped, because the ticket is high risk and spec-gate runs on it.

## Diagrams

None. The ticket is a single-component change outside the core control loop.

## Open questions

None.

## Overlap

No change from the last report. There is no overlap with the open tickets (ENG-105, ENG-109, ENG-110).
