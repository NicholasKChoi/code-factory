# ENG-162 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-162-mutation-items-script.md

Chore, component scripts, standard risk, ~140 LOC, no dependencies, On merge none, Source GitHub issue #215.
New `scripts/mutation-items.sh <checkout> <base>` lists test items (test, row, assertion) from the diff as `file:line kind text`, covering JS/TS, Python and Go. This repo's tests are Python and bash, so the issue's JS-only patterns would have missed them. Prose edits in `agents/implementer.md` (table, one row per item), `agents/review.md` Contract (compare against script output), `docs/guide.md` GATES row, and CHANGELOG. Criteria cover: kinds and languages, changed lines, moves, non-test files, unrecognized files, exit codes, prose rules, lint and acceptance.

Diagrams: none (single component).
Open questions: none.
ticket-lint with --spec: clean after fixing invariants and new-path wording.

Notes for the manager:
- The discovery report path given (reports/discovery/standalone-2026-11-26-1.md) does not exist; I used the issue body from GitHub.
- Size: well under 400 lines, no design needed.
- Overlap: `agents/acceptance-test.md` Report back has the same "one entry per break" wording. Review excludes acceptance-test's own tests, so I left it out of scope; the Rules-agree invariant may argue for a follow-up. `references/common.md` Tests step 4 ("For each break") is ENG-164's file; no edit here.
- The ticket file may have been touched by a sibling pass on disk; lint passed on the current contents.
