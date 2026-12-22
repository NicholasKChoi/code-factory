# ENG-269 ticket report 3 (re-spec 1)

Ticket: projects/engine/tickets/ENG-269-port-code-repo.md. Both spec-gate gaps were `[mechanical]`, so I applied each stated fix without re-exploring. For the pattern search, I read `scripts/code-repo.sh` and its test files at origin/main. I made no scratch checkout.

## Changes
- **Failure case corrected.** Scope item 1, the port item, Out of scope, and criterion 3 now record the `.sh`'s real behavior for a path outside a repo or a missing path. It prints nothing on stdout, git's `fatal:` text on stderr, and exits 128. The model's `exits` holds the documented 128 and 0. The port's docstring keeps its `Exit 128:` line. I dropped the `.` quirk and the BACKLOG `[follow-up ENG-269]` item.
- **`tests/acceptance/test_code_repo.py` given a disposition.** The file stays next to the model test. `SCRIPT` and the run path become `code-repo.py`. `header_exit_code` reads the docstring, with the same assertion that the header's exit code equals the real one. The `ReadFailed` prefix at line 97 becomes `code-repo.py: `.
- **Other tests that name the `.sh`, added as examples.** The pattern search found these, and the rule already covered them:
  - `test_drive_end_sweep.py`
  - `test_take_request.py`
  - `test_drive_loop.py` (`LITERAL` and its copy loop)
  - `test_python_allow_rules_migration.py` (`COPIED` and the "no code-repo script" row)
  - `bot/tests/test_discord.py`
- **`test_allow_coverage.py`.** The test that builds a `code-repo.sh` allow rule from the real plugin root is to be run at the base and edited only if it fails. I did not run it myself.
- **Re-spec history.** Appended `## Re-spec 1`, and the changed criteria carry `(respec 1)` tags.

## Lint
`ticket-lint.py` printed no errors. It printed `sibling-overlap` warnings against ENG-270, 271, 272, 273 and others. These are call-line and doc edits on shared hub files (`commands/manage.md`, `commands/upgrade.md`, `scripts/drive-loop.sh` and similar). Each is a mechanical rebase conflict, and none is work another ticket throws away. I left the dependencies unchanged.

Type and Risk are unchanged, and there are no open questions.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-269-port-code-repo.md
risk: high
questions: 0
