# ENG-289 spec-gate report 6

Read at `origin/main` (fetched). No scratch checkout made. `ticket-lint.py`: 0 errors. Its warnings:
- `review-only` (criteria 81, 87) and `code-search` (83, 88): the text is a prompt, doc, or implementer-report line, or the criterion names a test (83), so these are fine.
- `sibling-overlap` against ENG-275 to 288, 292 to 297, 300 to 307: edits to shared prompts, hub tests, and message text only, so these can run in parallel. ENG-290, 294, and 309 depend on this ticket. ENG-307 (in_review) also touches `drive-loop.sh` and `test_drive_loop.py`; a rebase conflict is possible but the order is safe.

Checked and fine:
- Item 1: `scripts/lock.sh`, `scripts/plugin.py` (`script_cmd`), and every named caller and test exist at the base. `code-repo.py` is absent at the base. The ticket depends on ENG-269 (needs_spec, not integrated) and says the `code-repo` form is whichever exists.
- Item 2: every criterion has an observable outcome, a test, or text no test can run. The attempt-count rule (the `.sh` header, rewritten as a rule) and the outside-the-waiter counter are stated. Mutation criteria (`lockf`, another mutex name, an unresolved symlink path) each name a test. The leave-as-is test list matches the base grep (`test_allow_coverage.py` sample strings at lines 205 to 242, `test_python_allow_rules_migration.py`, `test_allow.py`, `test_fixture.py`, `test_task_clones_migration.py`).
- Items 3, 8, 12, 17: Open questions are none; the owner answers are folded in; there is no input-validation or exception-clause issue.
- Item 5: the diagram is present.
- Item 9: On merge is one `criticalPaths` swap.
- Item 10: `high` is right (`criticalPaths` lock symbols, a lease).
- Item 11: the stale-name search at the base matches Scope item 3 (bot, hooks, commands, pipelines, references, scripts, tests); no `docs/`, README, or `templates/` site.
- Item 13: the `.sh` header, the `--wait` rule, and the lane and yield behavior match `lock.sh` at the base.
- Item 15: the flock(2) and sha1 equivalence and the archived-commit availability are listed.
- Item 16: the hotspots each have a failing test: mutex primitive and file (criterion 77), the `--wait` attempt rule (76), the hash of the real path (78), the unusable mutex exit (79), and the deleted file (85).

Notes (non-blocking):
- `tests/acceptance/test_design_ahead_model.py` (lines 89, 101, 105) also runs `scripts/lock.sh` and is not in the examples of Scope item 3. The "every test that runs ... `lock.sh`" rule covers it. The implementer's report should list it with the other edited tests.
- `test_drive_end_sweep.py:205` and `test_take_request.py:96` and `:171` copy or run `lock.sh` the same way and are covered by the same rule.
- `bot/run.py` has a function named `lock_sh` and `test_discord.py` has `LOCK_SH`. Renaming is optional.

## Verdict
verdict: READY
