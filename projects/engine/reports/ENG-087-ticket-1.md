# ENG-087 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-087-implementer-runs-own-acceptance-specs.md

Summary: Chore, component agents, Milestone none, Priority medium, Risk standard, size 0 business-logic lines (prompt text in `agents/implementer.md` and `references/common.md` Processes, plus consistency checks in review, acceptance-test, manage.md, and a CHANGELOG entry). Depends on none. Covers GitHub issue #73: the implementer writes an acceptance spec when a criterion names one, runs it by file under timeout, mutation-checks it (the per-row/case/assertion rule ENG-081 already set), and on a Bug runs it at the base. Full-suite runs, review's no-tests rule, and acceptance-test's post-review run stay unchanged.

Diagrams: none (single-component; one-line statement).
Open questions: none.
Overlap: ENG-081 (merged) restated the mutation unit; ENG-087 does not touch that wording, only extends who runs it to acceptance specs.
Notes: the discovery report is at `.claude/code-factory/discovery/standalone-2026-11-17-5.md`, not under `reports/discovery/`. `gh issue view` failed (Projects classic deprecation); the issue body was read with `gh api`. ticket-lint passed with no errors. No scratch checkout was made.
