# ENG-272 ticket report 3 (re-spec 1)

File: `projects/engine/tickets/ENG-272-port-state-version.md`

Finding (spec-gate-2, `[mechanical]`): the Scope item 3 test examples left out `test_python_allow_rules_migration.py`. Its `Headers` case runs `scripts/state-version.sh`, so it would fail after the `.sh` is deleted.

Changes:
- Added the test to the Scope item 3 examples. Its call runs the `.py` and the `required` assertion stays.
- Tagged the criterion on edited tests `(respec 1)`.
- Appended `## Re-spec 1`.
- Pattern search: `git grep state-version` at `origin/main` over `tests/`, `scripts/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/` and `README.md`. Every file found is already in Scope except two.
  - `scripts/allow.py` already has its own Scope line.
  - `tests/acceptance/modelcheck.py` only names the script, so it needs no edit.

Lint: no errors. Warnings:
- `sibling-overlap` with ENG-269 and the later M7 ports. They are small, separate edits to shared hub files, so they are rebase risk, not throwaway work.
- `review-only` on the prompt-text criterion, which is allowed because no test can run prompt text.

INVARIANTS.md note for the owner: its `scripts/*state*.sh` glob stops matching `state-version.py`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-272-port-state-version.md
risk: standard
questions: 0
