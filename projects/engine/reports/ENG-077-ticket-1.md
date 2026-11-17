# ENG-077 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-077-next-report-validate-agent-name.md

Chore, component scripts, ~8 LOC, no dependencies, Risk standard (rejecting previously accepted CLI input), standalone (Milestone none).

Scope: in scripts/next.sh, reject a `report` agent outside the counted kind form (`[a-z][a-z-]*`, as in `numbered`) with exit 2, stderr message, empty stdout. Also fix the header exit-code paragraph, add one acceptance test in tests/acceptance/test_next.py, and a CHANGELOG Unreleased entry. A grep found no caller of `next.sh report` in agents/, commands/, references/ or pipelines/ with a non-conforming name; the ticket still asks the implementer to re-check.

Criteria: rejects uppercase and digit names; hyphenated names still work; existing tests keep their assertions; header comment updated.

Diagrams: none required. Open questions: none. Overlap with open tickets: none found. Lint passed. No scratch checkout made.
