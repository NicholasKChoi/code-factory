# ENG-219 implementer report

- Ticket: ENG-219. Branch `eng-219-lint-runs-allow-coverage-and-migration-check`, tip e7e0ffc4f3494d5d1ffe08a73742ce7e2a1f979e: an empty commit on origin/main, since the change is only in the state dir and no code repo file changes.
- Checkout path: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-219-lint-runs-allow-coverage-and-migration-check`; verification ran in a scratch of origin/main (24b6c971c2cab02af2e52db2140f7f52a41ac31b), since removed.

## Files touched

- `/home/choin/git/code-factory/.claude/code-factory/REPO.md` line 22: `commands.lint` has ` && python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py && bash scripts/migration-check.sh` appended after the existing `fi`; earlier text unchanged. The edit is uncommitted in the state dir (the manager's state commit takes it).

## Tests

No test files added or edited. Verification through `run.sh` in a scratch of origin/main with the extracted lint value:

- Unmodified: exit 0 (allow-coverage: 19 tests OK, migration-check silent).
- Break 1, copied `migrations/001-state-clone.sh` to `migrations/001-dup.sh`: exit 1, `duplicate migration number 001: 001-dup.sh 001-state-clone.sh`.
- Break 2, appended a call to `${CLAUDE_PLUGIN_ROOT}/scripts/zz-nonexistent.sh foo` in `commands/init.md` (an added script file alone did not trip the test; the test checks prompt calls against allow rules): exit 1, `no allow.sh rule matches and the script is not exempt`.
- After reverting each break: exit 0.

## Mutation checks

No unit or acceptance test item is added or changed (`mutation-items.sh` has nothing to list); the two breaks above are the acceptance criterion 2 checks. They ran in the `mutate-ENG-219` scratch (created with `checkout.sh scratch`, removed after). No tree-record taken, as the task checkout does not exist; no dependency install needed (stdlib python and bash only).

## Doc claims

None added.

## Codegen, build, lint

No codegen or build for this change; the lint command itself was run (exit 0 above). shellcheck was whatever `run.sh` found locally; the command skips it with a note when absent.

## Invariant check

Rules agree across agents, State upgrades never skipped, Merging stays gated, Plugin paths portable: upheld; no code, agent, migration, or REPO.md format change (only a value of an existing field).

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: e7e0ffc4f3494d5d1ffe08a73742ce7e2a1f979e
