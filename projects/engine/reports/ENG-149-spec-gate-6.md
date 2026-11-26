# ENG-149 spec gate 6

Verdict: READY

ticket-lint: exit 0, no errors or warnings.

Checked against origin/main:
- Scope names exist: `start)` case, `boards_list`, `sigfile`, the installed-unit branch in `start`, `stop()` removing pid and signature files in `scripts/question-bot.sh`. The new test file is declared new. `test_question_bot_service.py` has `Usage` and the `--respect-manual` usage-error case, which asserts only `usage:`, so the added option does not break it.
- The `skipped:` prefix is read by `commands/drive.md:42`, `commands/file.md:47`, and the `commands/manage.md` Bot bullet (line 552 onward). Every stale prompt statement is in Scope.
- Stale-doc grep: `docs/guide.md` lines 353-357, 381, 407 and the script header are all in Scope. `docs/guide.md:165` (the `run.py` row) stays true, as the ticket says. No other repo file says one process serves every registered board, apart from `bot/run.py`, which is untouched.
- Tests that depend on the change: `test_control.py` and `test_allow_coverage.py` only reference the `start` command text and are unaffected. The question-bot tests keep their assertions.
- Risk `standard` is correct: no `criticalPaths` entry or strong-model trigger applies (`scripts/question-bot.sh` is not listed).
- No open questions. Q153 is folded into the body. On merge is `none`. Unverified assumptions is `none`, which is right because `bot/run.py` is not changed and no new external behavior is used.
- Criteria each have an observable outcome and a named break. The diagram matches the rule. Mutation criteria refer to code that exists: the manual check, the refusal placement, and the probe.

Gaps: none.

Notes (non-blocking):
- Criterion 3 says "four cases fail under a break of their own". The implementer should keep each case as its own subTest row so the mutation record maps one break to one row.
- The existing usage message `usage: question-bot.sh start --respect-manual <QUESTIONS.md>` could name `--only` for the paired case. This is optional, since the `Usage` test compares only the header to the usage output.
