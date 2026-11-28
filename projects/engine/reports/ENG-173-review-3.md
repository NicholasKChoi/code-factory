# ENG-173 review 3

Tip reviewed: 818db06b9b8ac09d4759d7e898d8a919c6e0ff75 (scratch review-eng-173-document-acceptance-teardown-rule). Diff vs origin/main: `CLAUDE.md` only, +8 lines (one bullet).

## Blocking findings

None.

## Acceptance criteria

- Criterion 1 (pass): The bullet states the whole-group kill and the assert, and names `BotCase` in `tests/acceptance/test_question_bot_stale.py` and `ScratchCase` in `tests/acceptance/fixture.py`. Each claim matches the code.
  - `BotCase.stop` (lines 56-63) loops over `self.wrappers` and calls `os.killpg(pid, SIGKILL)`. It then asserts `bot_lock_free()`.
  - `start` records the `bot.pid` pid. `question-bot.sh:177` launches the wrapper under `setsid`, so that pid is the group id.
  - `ScratchCase.setUp` registers `addCleanup(self.s.cleanup)`. `Scratch.cleanup` is `shutil.rmtree(root)`.
- Criterion 2 (pass): The bullet gives the reason: the wrapper's child can outlive a signal to the wrapper alone, and its loop keeps running after the scratch dir is removed. The wrapper's `while :` loop restarts the child, which fits this. It says the kill tolerates a gone group, and `BotCase.stop` catches `ProcessLookupError`.
- Criterion 3 (pass): Only `CLAUDE.md` changed. `py_compile` of `tests/acceptance/*.py` passes. I did not run `commands.acceptance`, because the diff touches no code.
- Criterion 4 (pass): INVARIANTS.md has no entry whose paths a `CLAUDE.md` bullet touches.

## Invariants, bot, lint

- No invariant is touched.
- No `reviewBot` block, so there is no bot reconciliation.
- Lint: only the `py_compile` part ran, and it is ok. `bash -n` and shellcheck are not relevant to this diff.

## Docs checks

I read every sentence of the bullet against `BotCase.stop`, `ScratchCase` and `question-bot.sh`. None says more than the code does. "Or the case's own `stop`" is accurate: ENG-170 uses `stop` for the bot. The bullet sits next to the existing `tests/acceptance/` bullet, and its wrapping matches the surrounding bullets.

## Non-blocking notes

- The implementer's out-of-scope note stands: `BotCase.stop` misses a wrapper whose `bot.pid` was never recorded. The lock assertion is the backstop. This is not a doc issue.

## Coverage

Reviewed: `CLAUDE.md`, `test_question_bot_stale.py` (BotCase), `fixture.py` (ScratchCase and Scratch.cleanup), `scripts/question-bot.sh` (start). I did no UI inspection, because there is no UI change. I ran `mutation-items.sh` on no ticket, because there is no test change.

verdict: APPROVE
tip: 818db06b9b8ac09d4759d7e898d8a919c6e0ff75
