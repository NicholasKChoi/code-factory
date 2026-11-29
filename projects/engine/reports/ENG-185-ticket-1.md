# ENG-185 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-185-standalone-pr-base-check.md

Bug, component scripts, standard risk, about 30 LOC, Depends on none. `scripts/pr.sh create` gets a script check. When an id is `milestone=none` and `<base>` equals any graph row's `branch` cell, `create` exits 2 with a stderr message and makes no `gh` call. The tech-lead step 4 and manage.md Batch gate prose state that a standalone base is `baseBranch`, and the docs/guide.md `PR` row gets the same note. Criteria cover the refusal (a regression test that fails at the base), the passing sides (the base branch, and a milestone id), a mixed batch, and the existing tests.

Root cause: the base is prose-built. The Batch gate hands tech-lead a task-to-branch-to-base list, and `pr.sh create` passes `<base>` straight to `gh pr create --base` without reading the graph. I could not establish from the code which step put the wrong base in the list, since the rows had no `dependsOn`. The ticket says so and scopes the script check as the backstop.

Docs line: `docs/guide.md`, `commands/manage.md`, and `agents/tech-lead.md` are listed, so no proposed docs item.

Diagrams: none (single component).

ENG-184 overlap: both edit `scripts/pr.sh`, but in different places. ENG-184 adds the `base` subcommand. This ticket changes `create`. The shared header text is the only possible textual conflict, so I set no dependency.

Choices to confirm:
- The check compares the base against row `branch` cells instead of reading `baseBranch`, because `pr.sh` has no REPO.md access. Archived rows are not checked, and the ticket lists that as out of scope.
- The test fixture `PrCase.graph` gives every row the same branch value `b`. The ticket tells the implementer to pin a distinct base where that collides.

Lint (`ticket-lint.py --spec`) printed no errors or warnings. Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-185-standalone-pr-base-check.md
risk: standard
questions: 0
