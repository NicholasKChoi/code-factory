# ENG-173 review 4

Full review of tip 818db06b9b8ac09d4759d7e898d8a919c6e0ff75. This report reissues review 3's approval with the `## Verdict` block.

## Blocking findings

none

## Acceptance criteria

- 1 (pass): The new `CLAUDE.md` bullet says a test that starts a background process kills its whole process group and then asserts the process is gone. It names `BotCase.stop` in `tests/acceptance/test_question_bot_stale.py` and `ScratchCase` in `tests/acceptance/fixture.py`.
  - `BotCase.stop` calls `os.killpg(pid, SIGKILL)` on each recorded wrapper pid, catches `ProcessLookupError`, then asserts `bot_lock_free()`.
  - `ScratchCase.setUp` registers `addCleanup(self.s.cleanup)`, and `Scratch.cleanup` is `shutil.rmtree`. So the bullet's "removes the scratch dir it runs in" is true.
  - The ENG-170 code is in the branch base: `BotCase.stop` is at HEAD.
- 2 (pass): The bullet says why a signal to the wrapper pid alone is not enough. The wrapper's child can outlive it, and its loop keeps running after the scratch dir is removed. It also says the group kill tolerates a gone group, which matches the `ProcessLookupError` catch.
- 3 (pass): The diff changes only `CLAUDE.md` (one bullet). No code, test, script, or REPO.md change. No test or mutation items apply.
- 4 (pass): No INVARIANTS.md entry covers `CLAUDE.md`.

## Doc claims checked

- "kills each recorded wrapper's group with `os.killpg`": true.
- "ignores `ProcessLookupError`": true.
- "asserts the bot's lock is free": true.
- "or the case's own `stop`": `BotCase.stop` is registered through `addCleanup(self.stop)` in `install`. True.

## Notes

- Lint, bot, and UI inspection do not apply: the diff is one Markdown bullet, there is no `reviewBot` block, and there is no UI.
- Non-blocking: `BotCase.stop` misses a wrapper whose pid was never recorded. The lock assertion is the backstop. This is not a doc issue.
- Placement and wrapping match the neighbouring bullets.

## Coverage

Reviewed `CLAUDE.md` (diff), `tests/acceptance/test_question_bot_stale.py` (`BotCase`), and `tests/acceptance/fixture.py` (`ScratchCase`, `Scratch.cleanup`).

## Verdict

verdict: APPROVE
tip: 818db06b9b8ac09d4759d7e898d8a919c6e0ff75
