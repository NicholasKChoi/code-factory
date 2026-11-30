# ENG-195 acceptance-test 16

Branch eng-195-retro-due-check, tip c941184793031cdb84e8d360cef2c15ebc7d0b3b, task checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-195-retro-due-check`. Base main, no dependency branch fetch needed.

## Tests written

None. The diff already adds spec files that cover every ticket criterion observable through the script boundary, so I wrote no duplicates:

- `tests/acceptance/test_retro_gather.py` (DueTest, StateShaAliasTest, TriggerTest, HandoffTest, SubcommandUsageTest, AllowRuleTest): `due` same-day, equal-sha, record, multi-row, reopen, reformat-only, working-tree, archived rows, no-sha, undecided; `stateSha` alias and `record`; `trigger` opening/closing/milestone.id/no previous/undecided; `handoff` keep/clear/delete, byte-identical boards, exit 1 paths; usage exit 2.
- `tests/acceptance/test_board_retro_migration.py`: insert, idempotent, byte-identical boards, stateVersion check.

The criteria on prose (manage.md, docs) are not expressible as tests (CLAUDE.md bans wording tests); they are for review.

## Run (harness ran, real git scratch repos)

Run through `run.sh` in the task checkout, per file with `unittest discover -s tests/acceptance -p <file>`:
- test_retro_gather.py: 43 tests, OK, 0 skipped.
- test_board_retro_migration.py: 5 tests, OK.
- test_state_version.py: 2 tests, OK.
- Unit `bot/tests`: 147 tests OK, 56 skipped. Cause: `discord.py` is not installed in the sandbox, a condition REPO.md `## Tooling gaps` names (CI installs it). Not a setup failure; not acceptance tests.

Lint: `bash -n` over scripts and migrations, `py_compile`, and `shellcheck -S warning` all pass. No files changed, so nothing to commit.

## Skipped tests

Only the 56 discord.py bot unit tests above (permitted: named in Tooling gaps).

## Mutation checks

None required: I added no test, row, claimed case, or assertion, and changed no pre-existing one. No scratch checkout was created, so no `tree-record.sh` pair applies. The implementer's report carries the mutation record for the spec files it wrote.

## Failures

None.

## Criteria not expressible

The prose and docs criteria (manage.md step 2, Handoffs, status; pipelines; guide; template wording) are not testable in this harness without wording tests.

## Verdict
verdict: PASS
tip: c941184793031cdb84e8d360cef2c15ebc7d0b3b
