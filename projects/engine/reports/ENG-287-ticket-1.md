# ENG-287 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-287-port-run-command.md`

Summary: "Port run.sh to run-command.py". Type Feature, component scripts, Milestone M7, Risk standard. `run.sh` is not in REPO.md criticalPaths, and none of the PROJECT.md strongModelTriggers applies, so the planner's tier stands. About 45 logic lines. Depends on ENG-264, ENG-266, ENG-268, ENG-286, as the manager gave them.

Scope:
- Model `models/run.json` and `test_run_model.py`, passing on the live `.sh` first.
- `scripts/run-command.py`: usage, exit 2, `cd`, `locate` through `script_cmd`, the `shellSetup` reader, setup `eval` with discarded output, exit 2 on failure, `exec` of `bash -c` over the joined arguments.
- Callers: `serve.sh`'s call line and header, prompt call lines and mentions, the allow script's header comment, and the tests that name the script.
- `scripts/run.sh` is deleted.

The two tests the plan did not name:
- `test_allow.py`'s flag-combination test expects a `/scripts/run.sh ` rule.
- `test_task_clones_migration.py` asserts the current-path `bash .../run.sh *` rule after the `--with-run` opt-in.

Both fail once `run.sh` is gone, because allow emits the `.sh` rule only while the file exists. The ticket updates them. The old-path rule strings those tests feed to the frozen migration 005 stay.

Criteria: model on both impls, usage and missing-dir exits, exit-code pass-through, `shellSetup` export and failure, argument joining, and `exec` (the command's parent pid equals the caller's, in a new `test_run_command.py`). `script_cmd("run")` resolves to `run-command.py`. Also covered: `test_serve.py`, `test_fixture.py`, `test_checkout.py`, `test_allow*.py`, the load budget, and no leftover `run.sh` name.

Diagrams: none. The single-component sentence is used.

Open questions: none.

Searches (`git grep` at origin/main over everything except `.claude` and `migrations`):
- `run.sh` is named only in `agents/` (acceptance-test, implementer, review, suite), `commands/` (init, manage), `references/common.md`, the allow script header and rule line, `serve.sh`, and the tests above.
- `commands/upgrade.md`'s check list has no `run` line. `docs/`, `README.md`, `templates/`, `hooks/`, and `bot/` name none. `bot/run.py` is a different file.
- No Python caller or message parser names `run.sh`.
- `migrations/005-task-clones.sh` names it in a comment and a regex over old rules. It is frozen and stays.

Lint (`ticket-lint.py --graph --spec`): no errors after the Invariants field was fixed. Warnings left standing:
- `sibling-overlap` with ENG-267 (`allow`): ENG-287 depends on ENG-268, which depends on ENG-267, so it waits for it transitively. The linter cannot see this because ENG-268 has no graph row yet.
- `sibling-overlap` with ENG-282 (checkout model): it names `test_checkout.py` and `README.md`. ENG-287 edits one `run.sh` call line in `test_checkout.py`, a mechanical hub-style conflict the rebase agent resolves. ENG-282 is test-only.
- Overlaps on `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, and `references/common.md` are hub-style one-line mention edits. The upgrade.md hit is only the sibling's word match; ENG-287 does not edit it.
- Path warnings for the new files `scripts/run-command.py` and `locate.py`.
- `depends`: ENG-268 has no graph row yet.
- `review-only` on the prose criterion over prompts and docs, which no test can run (its call lines are proven by `test_allow_coverage.py`).

Q1 (owner answer on names in messages): the search found no other script's message or parser naming `run.sh`, so the ticket changes none. Only `serve.sh`'s header comment names it.

Scratch checkout: none made. Files were read through `git grep`/`git show` at origin/main and the foundation tickets' Scope.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-287-port-run-command.md
risk: standard
questions: 0
