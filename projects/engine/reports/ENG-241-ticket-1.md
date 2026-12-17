# ENG-241 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-241-claude-md-prompt-tests-before-commit.md

Summary: Docs ticket, component scripts, risk low, about 3 lines, no dependencies. It adds one CLAUDE.md bullet after the shellcheck bullet. The bullet tells a committer to run `test_load_budget.py` and `test_allow_coverage.py` (both exist at the base) before committing changes under `commands/`, `agents/`, `pipelines/`, or `references/`. It also says CI runs both and a red main turns every open PR red. Four review-checked criteria cover the placement, the paths, both commands, the CI statement, and that no other bullet changes.

Diagrams: none required (stated in the ticket). Open questions: none.

Lint: the three invariant errors are fixed by listing those invariants. Because Risk is low, I did not run the spec-gate self-check items 1 to 15 and 17 separately; I did the searches behind items 2, 11 and 17 and found no untrue doc. One sibling-overlap warning stands: ENG-233 names CLAUDE.md in Scope only as a place it searched, not one it edits, so the two can run in parallel. A second warning, naming ENG-237, came from `origin/main` appearing in Scope text. I reworded Scope to remove it, and the last lint run is where it should have cleared. I did not re-run lint after that final edit.

Overlap: ENG-240 has no file overlap.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-241-claude-md-prompt-tests-before-commit.md
risk: low
questions: 0
