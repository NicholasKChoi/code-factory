# ENG-139 review 5

Verdict: APPROVE
Branch eng-139-question-bot-stale-messages, tip 882eb46, diff against origin/main (3af2768). Gate that bounced review 3, so a full review. Rework 1 changed only the test file: it deleted `assertIn("started", ...)`.

## Blocking findings
None. Review 3's finding is resolved by the assertion deletion. The helper `assert_mismatched_bot_left_running` (test_question_bot_service.py:137) now calls `self.start()` bare.

## Acceptance criteria
- Disabled unit, mismatched bot: exit 1, unit and restart command named, no "cannot reach": pass. Code `scripts/question-bot.sh:150`; the test asserts returncode 1, RESTART, no "cannot reach", and the bot still running. The base failure on "cannot reach" is recorded in the implementer reports.
- INVOCATION_ID set: pass. The same helper runs with `INVOCATION_ID`; the env var is popped in a cleanup.
- Pre-existing tests keep assertions: pass. The diff only adds; the exit-4 `normal-shell:` path is untouched.
- `service()` comment lists unit file, systemctl reaching the user manager, and enabled, and keeps the INVOCATION_ID sentence: pass. It matches the code at lines 98-101.
- No INVARIANTS.md regressions: pass. The change is one stderr message, one comment, and tests.

## Mutation record
Implementer report 4 re-ran four breaks against the final test, each failing its own assertion in both tests: base "cannot reach" text, restart command dropped, `exit 0`, and `stop; exit 1`. They cover returncode, RESTART, "cannot reach", and `bot_running`. Every remaining assertion has a failing break. The task checkout hashes before and after match (empty status; `e69de29`). Review 3's non-blocking hash mismatch is resolved.

## Linter
`bash -n`, `shellcheck -S warning` on question-bot.sh, and `py_compile` on the test: clean. I did not run the full `commands.lint` string.

## Doc claims, conventions
The new message and the `service()` comment match the code. The CHANGELOG entry is accurate. The tests share a helper and follow the sibling `ReachableService` tests. No `reviewBot` block was used.

## Non-blocking notes
None new.

## Coverage
Full diff (3 files) and the delta from 3c52ba0. No UI, no acceptance tests run (common.md). Scratch removed.
