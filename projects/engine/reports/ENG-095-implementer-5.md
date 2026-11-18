# ENG-095 implementer report 5

Ticket ENG-095, branch eng-095-reconcile-cleans-merge-body, tip 8d9f22bdbed59c06613a7f79552315cfc0096418 (base main 0186748), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-095-reconcile-cleans-merge-body.

Status: needs_review

## Files
- commands/manage.md: `Mode: run` step 0 Merges gets the `merge-message.sh clean "$PROJECT_DIR" <n>` instruction for each merged PR, and the non-zero-exit rule.
- tests/acceptance/test_merge_message.py: `RUN`, `STEP_ONE`, `RECONCILE_CLEAN`, `reconcile_problems`, `ReconcileCleanProseTest` (own table and class, keyed on `## Mode: \`run\`` via `manage_sections()`).
- CHANGELOG.md: one Unreleased bullet.

## Tests
- Single-file run: `python3 -m unittest discover -s tests/acceptance -p test_merge_message.py` gives 23 tests OK.
- `bot/tests` unit suite OK (83 tests, 21 skipped, no discord.py). `test_manage*.py` acceptance OK (6 tests).
- Lint: the `py_compile` and `bash -n` parts ran; shellcheck was run if present. The full lint string was not run through run.sh (quoting problem on my side). The change touches no script.
- Invariants encoded: the merged-PR clean instruction exists, the failure rule exists, and both sit in step 0, before the top-level "1. spec-gate on" item.
- I did not run the whole acceptance suite, which is acceptance-test's job.

## Mutation checks
- manage.md "also run" changed to "run": the dropped-phrase row "reconcile runs clean for each merged PR" failed, as did the main test and the moved-case row. Undone.
- manage.md "reconcile outcome" changed to "outcome": the "a failed clean logs an issue..." rows failed. Undone.
- test_merge_message.py `step_zero = section[:step_one]` changed to `section`: both moved-case rows failed. Undone.
- Removed an extra "step 1 begins" branch I had added that no break could fail.

## Doc claims
- manage.md "removes a merge-body file an interrupted Auto-merge left": `scripts/merge-message.sh clean` removes `pr-<n>-merge-body-<k>.md` (CleanTest).
- CHANGELOG bullet: matches the diff and names no ticket id.

## Other
- No pre-existing tests edited. No Unverified assumptions added.
- Invariants: no gh pr create, ready, or merge step added. `${CLAUDE_PLUGIN_ROOT}` is used for the plugin path.
- Out-of-scope findings: none.
