# ENG-173 docs report

- Ticket: ENG-173; branch eng-173-document-acceptance-teardown-rule; tip 818db06b9b8ac09d4759d7e898d8a919c6e0ff75
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-173-document-acceptance-teardown-rule

## Docs touched

- `CLAUDE.md`: one bullet after the `tests/acceptance/` bullet.

## Doc claims

- "kills the process's whole process group, not only the recorded wrapper pid": `test_question_bot_stale.py:BotCase.stop` calls `os.killpg(pid, SIGKILL)` on each pid in `self.wrappers` (pids read from `bot.pid` in `start`); `scripts/question-bot.sh` starts the wrapper with `setsid`, so its pid is the group id.
- "the wrapper's child can outlive a signal to the wrapper alone": the ticket's stated rationale (ENG-170 leak); `BotCase.stop` uses a group kill for this reason. Not reproduced here.
- "`ScratchCase` (`tests/acceptance/fixture.py`) removes the scratch dir it runs in": `ScratchCase.setUp` does `addCleanup(self.s.cleanup)`; `Scratch.cleanup` is `shutil.rmtree(self.root)`.
- "tolerate a group that is already gone": `BotCase.stop` catches `ProcessLookupError`.
- "asserts the bot's lock is free": `BotCase.stop` ends with `assertTrue(self.bot_lock_free(), ...)`.
- "ignores `ProcessLookupError`": same `except` clause.

## Removed claims

None.

## CONTEXT.md Design docs rows

None.

## Checks

- Lint (`bash -n`, `py_compile` part of `commands.lint`): ok. shellcheck not run separately; no script changed.
- Codegen: not configured. `commands.acceptance` not run (docs-only change, no code touched).
- Links: none added.

## Out-of-scope findings

- `BotCase.stop` loses a wrapper whose `bot.pid` was not recorded by `start` (for example a `start` that exits non-zero before writing it); the lock assertion is the backstop. Not a doc issue.

## Verdict

verdict: needs_review
tip: 818db06b9b8ac09d4759d7e898d8a919c6e0ff75
