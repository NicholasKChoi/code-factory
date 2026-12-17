# ENG-237 spec-gate report 6

Read at origin/main. ENG-234 and ENG-238 are integrated. ENG-236 is `needs_spec` and not integrated, and Scope tells the implementer to read its edits at the task's base. Lint: no errors. It gave one review-only warning on criterion 4, which is doc, prompt, and comment text and may stay reviewer-confirmed. It also gave sibling-overlap warnings, covered in Notes.

## Notes

- Every site the ticket quotes still matches origin/main.
  - `scripts/rebase.sh` lines 39 and 222-223.
  - `commands/manage.md` lines 252, 985, 1184, 1237, 1243, 1299, 1960, 1994, 2095, and 2102.
  - `agents/rebase.md` lines 3, 26, and 31.
  - `docs/guide.md` lines 151 and 300.
  - `README.md` line 49, `commands/init.md` line 184, and `commands/upgrade.md` lines 51 and 63.
  - `scripts/allow.sh` line 12.
  - `MANAGE_LIMIT` is 180000 in `tests/acceptance/test_load_budget.py`. ENG-238 is integrated, so the ticket's headroom rule can be met.
- Sibling-overlap warnings (ENG-225 to ENG-228, ENG-233, ENG-239) are acceptable. Each ticket edits different sentences of the same files, and any merge conflict is the rebase path's job. ENG-240 and ENG-241 depend on ENG-237, so the ordering is already in the graph.
- The ticket must be implemented after ENG-236 integrates. Depends on states this.
- High risk: the force-push gate is the row-status, merge-state, and stack check in `rebase.sh`. Criteria 1 to 3 name `ForkTest` tests that fail if the gate breaks in either direction.
- Item 17: the ticket adds no exception clause. It removes a restriction and lists every statement of it.

## Verdict

verdict: READY
