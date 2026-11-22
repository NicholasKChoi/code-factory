# ENG-139 review 3

Verdict: REQUEST CHANGES
Branch eng-139-question-bot-stale-messages, tip 3c52ba0, diff against origin/main (3af2768, already contains ENG-128).

## Blocking findings
1. tests/acceptance/test_question_bot_service.py:138 - test - `assertIn("started", self.start())` in `assert_mismatched_bot_left_running` is an assertion the diff adds, and the implementer's Mutation checks list no break that fails it. The breaks listed fail the returncode, RESTART, "cannot reach", and `bot_running` assertions; none targets the first start. Direction: either record a break that fails only this assertion (for example, in `scripts/question-bot.sh` `start`, drop the `echo "started (pid ...` line on the success path; the first `start()` then returns without "started" while the bot still launches, and the mismatch assertions still hold), or delete the assertion if the `bot_running` check is judged enough. Also record the breaks again against the final test: the report says the breaks were not re-run after two assertions were deleted.

## Acceptance criteria
- Disabled unit, mismatched bot: exit 1, restart command named, no "cannot reach": pass. Code `scripts/question-bot.sh:150` has the new message; the test asserts returncode 1, RESTART, no "cannot reach", and the bot still running. The implementer records both new tests failing at the base on `'cannot reach' unexpectedly found`.
- INVOCATION_ID set: pass. The test sets `INVOCATION_ID`; the rejected alternative (ignoring INVOCATION_ID) is in the mutation record and fails only this test.
- Pre-existing tests keep assertions: pass. The diff only adds to the test file; the exit-4 `normal-shell:` path is unchanged.
- `service()` comment states all three conditions: pass. It matches `-f $unit_file`, `command -v systemctl`, `is-enabled`, and the INVOCATION_ID sentence is kept.
- No INVARIANTS.md regressions: pass (see below).

## Invariants
Rules agree across agents (docs and manage.md describe only exit 4, unchanged): holds. Merging stays gated, plugin paths stay portable: untouched.

## Doc claims
The new message and the `service()` comment match the code. The CHANGELOG entry matches the branch.

## Linter
The `commands.lint` string run in the scratch (`bash -n`, `py_compile`, `shellcheck -S warning`) printed no issues.

## Bot, conventions
No `reviewBot` use run. The new tests follow the sibling `ReachableService` tests in the same file and share a helper, so there is no repeated block.

## Non-blocking notes
- The mutation record's before and after task-checkout hashes do not match; the implementer attributes this to deleting two assertions in the task checkout during the run. No break was made in the task checkout.
- Local `main` is stale against origin/main (the implementer's out-of-scope note).

## Coverage
Reviewed the full diff (3 files), the `start` and `service` code, and the greps for the old message text (only exit-4 descriptions remain, unchanged). No UI, no acceptance tests run. Scratch removed.
