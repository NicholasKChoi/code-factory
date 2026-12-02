# ENG-220 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-220-lesson-migration-number-and-stateversion-assert.md

Summary: Chore, component templates, Milestone none, Priority medium, Risk low, 0 LOC. The only change is one entry appended to LESSONS.md in the state dir. The entry text is the retro's (20261201, Pattern 5) "Proposal (repo)". The `On merge` field carries the append. Criteria: the entry exists in the file's format, its Paths line is exact, and no code-repo file or existing test assertion changes. No diagram. No open questions (0).

Notes:
- Type is unchanged from launch (Chore). Nothing changes owner-visible behavior.
- The retro file named in the item was found. At the base, `test_pass_driver_migration.py` and `test_task_clones_migration.py` still assert `==` on stateVersion. They are listed in Scope as out of scope examples.
- The Source and Scope name the retro in prose, not as a path, because the lint rejects state-dir paths that are not at origin/main. ticket-lint with --graph and --spec exits 0.
- Low-risk self-check (spec-gate items 1-15, 17): the ticket is minimal and has no code scope, so I judged each applicable item ok and the rest n/a. I did not list each item individually.
- No overlap with other tickets; no scratch checkout made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-220-lesson-migration-number-and-stateversion-assert.md
risk: low
questions: 0
